"""Offline named wake, with the original wake model as a fallback."""
import json
from functools import lru_cache
import re
from pathlib import Path
import numpy as np
from openwakeword.model import Model

@lru_cache(maxsize=1)
def preferred_name():
    try:
        name=(Path.home()/".jarvis-history/assistant-name").read_text().strip()
        if re.fullmatch(r"[A-Za-z]{2,22}",name):
            return name.title()
    except (OSError,UnicodeError):
        pass
    return "Jack"

def supported(name):
    try:
        import dictation
        return dictation.model().vosk_model_find_word(name.lower())>=0
    except Exception:
        return False

def phrase(name):
    return "Hey "+name if supported(name) else "Hey Jarvis"

class Detector:
    def __init__(self):
        root = Path('/opt/voice/models')
        self.legacy=Model(wakeword_models=[str(root/'hey_jarvis_v0.1.onnx')],
                     melspec_model_path=str(root/'melspectrogram.onnx'),
                     embedding_model_path=str(root/'embedding_model.onnx'),
                     inference_framework='onnx')
        self.reset()

    def reset(self):
        self.legacy.reset()
        self.rec=None
        self.matches=0
        self.last_partial=''
        self.floor=25.
        self.quiet=0
        self.peak=0.
        preferred_name.cache_clear()
        self.words=phrase(preferred_name()).lower()
        if self.words!="hey jarvis":
            import dictation, vosk
            # Give close sounds somewhere to go besides the requested name.
            name=self.words.split()[1]
            grammar=[self.words,"[unk]","pay "+name,"hi","hello","hey you",
                "they will","a deal","page two","okay","today","the","a","you","she",
                "it","he","and","say","day","hill","still","jail"]
            grammar+=["hey "+alt for alt in ("jack","jill","bill","jim","joe","john","chill","george","will","jarvis") if alt!=name]
            self.rec=vosk.KaldiRecognizer(dictation.model(),16000,json.dumps(grammar))
            self.rec.SetWords(True)

    def hears_name(self,chunk):
        if self.rec is None:return False
        # Endpoint lag can leave background words at the front of the next
        # request. End the old utterance on a short acoustic gap. Keep all
        # phrase and confidence checks, including for the flushed final result.
        samples=np.frombuffer(chunk,dtype="<i2").astype(np.float32)
        rms=float(np.sqrt(np.mean(samples*samples))) if samples.size else 0.
        self.floor=min(self.floor*1.035+0.3,self.floor*.8+rms*.2)
        if rms>max(14.,self.floor*2.4):
            self.peak=max(rms,self.peak)
            self.quiet=0
        elif self.peak:
            self.quiet+=1
        final=self.rec.AcceptWaveform(chunk)
        if final or self.quiet>=(6 if self.last_partial=='hey' else 4):
            self.last_partial=''
            self.peak=self.quiet=0
            if not final:
                result=self.rec.FinalResult()
                self.rec.Reset()
            else:result=self.rec.Result()
            self.matches=0
            words=json.loads(result).get("result",[])[:2]
            return (" ".join(w["word"] for w in words)==self.words and
                    all(w["conf"]>=.65 and w["end"]-w["start"]>=.08 for w in words)
                    and words[1]["start"]-words[0]["end"]<.45)
        text=json.loads(self.rec.PartialResult()).get("partial","")
        # A following command must not erase a valid phrase. Only accept an
        # exact two-word prefix, never a name appearing later in conversation.
        self.last_partial=text
        match=text==self.words or text.startswith(self.words+" ")
        self.matches=self.matches+1 if match else 0
        return self.matches>=3

def load():
    return Detector()

def score(model, chunk):
    if model.rec is not None:return float(model.hears_name(chunk))
    return max(model.legacy.predict(np.frombuffer(chunk,dtype='<i2')).values())

if __name__ == '__main__':
    import sys
    model = load()
    for filename in sys.argv[1:]:
        model.reset()
        data = bytes(64000) + Path(filename).read_bytes() + bytes(32000)
        print(filename,max(score(model,data[i:i+2560]) for i in range(0,len(data)-2559,2560)))
