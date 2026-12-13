from pathlib import Path
import numpy as np
import health
def tone(freq):return np.rint(np.sin(np.arange(1920)*freq*2*np.pi/24000)*11000).astype('<i2').tobytes()
def samples(b):return np.frombuffer(b,dtype='<i2')
x=health.WakeResampler()
a=x.convert(tone(440))
b=x.convert(tone(440))
assert len(a)==2560 and a+b==health.WakeResampler().convert(tone(440)*2)
assert np.std(samples(a)[50:])>7400
assert np.std(samples(health.WakeResampler().convert(tone(10000)))[50:])<100
assert health.WakeResampler().convert(bytes(3840))==bytes(2560)
assert health.input_path("wake") is not health.input_path(24000)
assert health.input_path("wake").rate==24000
src=Path('agent.py').read_text()
assert src.count("await microphone(24000)")==2 and "microphone(16000)" not in src
print('Common call input, independent meters, frame length, silence, continuity, passband and alias rejection passed')
