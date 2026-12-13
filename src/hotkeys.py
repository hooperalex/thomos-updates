"""Passive Linux media key listener. Filter keycodes in the kernel, never grab input."""
import ctypes, fcntl, os, pwd, selectors, struct, subprocess, time
from pathlib import Path

EVENT=struct.Struct('@llHHi')
KEYS={113:'mute',114:'down',115:'up',64:'down',65:'up',66:'recovery'}

def listen(path):
    fd=os.open(path,os.O_RDONLY|os.O_NONBLOCK)
    try:
        mask=ctypes.create_string_buffer(sum(1<<code for code in KEYS).to_bytes(96,'little'),96)
        # EVIOCSMASK for EV_KEY on Linux. Discard anything pending before registration.
        fcntl.ioctl(fd,0x40104593,struct.pack('IIQ',1,len(mask),ctypes.addressof(mask)))
        try:
            while os.read(fd,EVENT.size*64):pass
        except BlockingIOError:pass
        return fd
    except BaseException:
        os.close(fd)
        raise

def perform(action):
    if action=='recovery':
        subprocess.run(['/usr/bin/chvt','2'],timeout=4)
        return
    uid=pwd.getpwnam('voice').pw_uid
    prefix=['/usr/sbin/runuser','-u','voice','--','env',f'XDG_RUNTIME_DIR=/run/user/{uid}','/usr/bin/wpctl']
    def audio(*args):
        subprocess.run(prefix+list(args),timeout=3,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    sink='@DEFAULT_AUDIO_SINK@'
    if action=='mute':audio('set-mute',sink,'toggle')
    else:
        if action=='up':audio('set-mute',sink,'0')
        audio('set-volume','-l','1.0',sink,'5%+' if action=='up' else '5%-')

def main():
    sel=selectors.DefaultSelector()
    paths=set()
    scan=last=0
    while True:
        if time.monotonic()>=scan:
            scan=time.monotonic()+3
            for path in set(Path('/dev/input').glob('event*'))-paths:
                try:fd=listen(path)
                except OSError:continue
                sel.register(fd,selectors.EVENT_READ,path)
                paths.add(path)
        for key,_ in sel.select(2):
            try:raw=os.read(key.fd,EVENT.size*64)
            except BlockingIOError:continue
            except OSError:raw=b''
            if not raw:
                paths.discard(key.data)
                sel.unregister(key.fd)
                os.close(key.fd)
                continue
            for _,_,kind,code,value in EVENT.iter_unpack(raw):
                if kind!=1 or code not in KEYS or not value:continue
                action=KEYS[code]
                if value==2 and action in ('mute','recovery'):continue
                if time.monotonic()-last<.09:continue
                last=time.monotonic()
                try:perform(action)
                except (OSError,subprocess.TimeoutExpired):pass

if __name__=='__main__':main()
