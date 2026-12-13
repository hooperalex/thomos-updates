"""Offline spelling for a single focused field. No transcript logging."""
import asyncio
import json
import string
import time
from functools import lru_cache
import vosk

vosk.SetLogLevel(-1)
alphabet = "alpha bravo charlie delta echo foxtrot golf hotel india juliet kilo lima mike november oscar papa quebec romeo sierra tango uniform victor whiskey x ray yankee zulu".replace('x ray','xray').split()
symbols = dict(zip(alphabet,string.ascii_lowercase))
symbols.update(zip("zero one two three four five six seven eight nine".split(),string.digits))
symbols.update(dict(at='@',dot='.',dash='-',underscore='_',plus='+',bang='!',hash='#',
                    dollar='$',percent='%',star='*',ampersand='&',question='?',space=' ',
                    colon=':',semicolon=';',comma=',',slash='/',backslash='\\',equal='=',
                    tilde='~',caret='^',pipe='|',quote='"',apostrophe="'",less='<',greater='>',
                    left='(',right=')',open='[',close=']',brace='{',endbrace='}',backtick='`',
                    gmail='gmail',com='com',yahoo='yahoo',outlook='outlook',x='x',juliett='j'))
commands=['capital','uppercase','lowercase','undo','clear','finish','cancel','entry','ray','[unk]']
tool={'name':'local_entry','description':'Switch off cloud audio and enter local spelling mode for the visible email or password field. Never request or repeat the password.',
      'inputSchema':{'type':'object','properties':{'field':{'type':'string','enum':['email','password']}},'required':['field'],'additionalProperties':False}}


@lru_cache(maxsize=1)
def model():
    return vosk.Model('/opt/voice/models/vosk-model-small-en-us-0.15')


class Spelling:
    def __init__(self):
        self.value=''
        self.capital=False

    def accept(self,text):
        for word in text.split():
            if word=='cancel':
                return 'cancel'
            if word=='finish':
                return 'finish' if self.value else 'cancel'
            if word in ('capital','uppercase'):
                self.capital=True
            elif word=='lowercase':
                self.capital=False
            elif word=='undo':
                self.value=self.value[:-1]
            elif word=='clear':
                self.value=''
                self.capital=False
            elif word in symbols:
                char=symbols[word]
                self.value+=char.upper() if self.capital else char
                self.capital=False
        return None


async def say(text):
    audio=await asyncio.create_subprocess_exec('espeak-ng','-s','158','--stdout',text,stdout=-1)
    wav,_=await audio.communicate()
    player=await asyncio.create_subprocess_exec('paplay','--raw','--format=s16le','--channels=1','--rate=22050',stdin=-1)
    await player.communicate(wav[44:])


async def enter(field,microphone,update):
    browser=await asyncio.create_subprocess_exec('voice-screen','entry',field,stdin=-1,stdout=-1)
    mic=None
    try:
        ready=await asyncio.wait_for(browser.stdout.readline(),12)
        if not ready:
            await say('Please focus the '+field+' field first.')
            return
        host=json.loads(ready)['host']
        decoder=vosk.KaldiRecognizer(await asyncio.to_thread(model),16000,json.dumps(list(symbols)+commands))
        spelling=Spelling()
        await say('Local '+field+' spelling on '+host+'. Use Alpha, Bravo, and digits. Say finish or cancel.')
        mic=await microphone(16000)
        deadline=time.monotonic()+35
        while time.monotonic()<deadline:
            chunk=await asyncio.wait_for(mic.stdout.readexactly(3200),3)
            if not decoder.AcceptWaveform(chunk):
                continue
            text=json.loads(decoder.Result())['text']
            if not text:
                continue
            deadline=time.monotonic()+35
            result=spelling.accept(text)
            update(len(spelling.value))
            if result=='finish':
                browser.stdin.write(json.dumps(spelling.value).encode()+b'\n')
                await browser.stdin.drain()
                reply=await asyncio.wait_for(browser.stdout.readline(),8)
                await say('Entered.' if reply.strip()==b'entered' else 'The field changed. Entry cancelled.')
                return
            if result=='cancel':
                break
        await say('Entry cancelled.')
    finally:
        for process in (browser,mic):
            if process and process.returncode is None:
                process.terminate()
                await process.wait()
