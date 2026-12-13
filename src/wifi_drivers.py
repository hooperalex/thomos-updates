"""Fixed local hardware probes and idle Debian maintenance. No device data is uploaded."""
import fcntl, http.client, json, os, re, shutil, subprocess, sys, tempfile, time
from pathlib import Path

SYS=Path('/sys')
FW=Path('/usr/lib/firmware')
STATE=Path('/var/lib/thomos-maintenance')
FAMILIES={'8086':'iwlwifi','10ec':'realtek','0bda':'realtek','168c':'atheros','0cf3':'atheros',
          '17cb':'atheros','14e4':'brcm80211','02d0':'brcm80211','0a5c':'brcm80211','14c3':'mediatek',
          '1814':'mediatek','0e8d':'mediatek','148f':'mediatek','11ab':'libertas','1b4b':'libertas'}
B43=('b43/ucode30_mimo.fw','b43/n16initvals30.fw','b43/n16bsinitvals30.fw')
APT=['apt-get','-o','Acquire::Languages=none','-o','Acquire::Retries=1','-o','Acquire::https::Timeout=15',
     '-o','DPkg::Lock::Timeout=30','-o','Acquire::AllowInsecureRepositories=false',
     '-o','APT::Get::AllowUnauthenticated=false','-o','Dpkg::Options::=--force-confold']
def read(path):
    try:return path.read_text().strip().lower().removeprefix('0x')
    except OSError:return ''

def devices():
    found=[]
    for p in (SYS/'bus/pci/devices').glob('*'):
        if not read(p/'class').startswith('0280'):continue
        found.append((read(p/'vendor'),read(p/'device'),read(p/'subsystem_device'),(p/'driver').resolve().name if (p/'driver').exists() else 'unbound'))
    for p in (SYS/'bus/usb/devices').glob('*'):
        v=read(p/'idVendor')
        if v not in FAMILIES:continue
        for child in p.parent.glob(p.name+':*'):
            driver=(child/'driver').resolve().name
            if (child/'net').exists() and any((iface/'wireless').exists() or (iface/'phy80211').exists() for iface in (child/'net').glob('*')):
                found.append((v,read(p/'idProduct'),'',driver))
                break
    return found

def command(args,timeout=20):
    return subprocess.run(args,check=False,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,
        text=True,errors='replace',timeout=timeout,env={'PATH':'/usr/sbin:/usr/bin:/sbin:/bin','LC_ALL':'C','DEBIAN_FRONTEND':'noninteractive'})

def start():
    cards=devices()
    for v,d,sub,_ in cards:
        if v=='14e4' and (d=='4359' or sub=='0607'):
            command(['modprobe','bcma']);command(['modprobe','b43'])
        elif v=='14e4' and d=='4727':command(['modprobe','brcmsmac'])
        elif v=='10ec' and d=='8176':command(['modprobe','rtl8192ce'])
    for p in (SYS/'bus/pci/devices').glob('*'):
        if read(p/'vendor')=='8086' and read(p/'device')=='1e20':
            command(['modprobe','snd_hda_intel'])
            param=SYS/'module/snd_hda_intel/parameters/power_save'
            if param.exists():
                try:param.write_text('0')
                except OSError:pass
    command(['nmcli','--wait','5','radio','wifi','on'])
    return cards

def idle():
    try:
        c=http.client.HTTPConnection('127.0.0.1',8090,timeout=2)
        c.request('GET','/status')
        return c.getresponse().read(32) in (b'off',b'sleep',b'recovering')
    except (OSError,http.client.HTTPException):return False

def report(message):
    print(message,flush=True)
    tmp=STATE/'last.tmp'
    tmp.write_text(message+'\n')
    tmp.replace(STATE/'last')

def packages(cards):
    return sorted({'firmware-'+FAMILIES[v] for v,d,s,_ in cards if v in FAMILIES and not (v=='14e4' and (d=='4359' or s=='0607'))})

def update(manual=False):
    STATE.mkdir(parents=True,exist_ok=True)
    with (STATE/'lock').open('a') as lock:
        try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError:return print('An update is already running.')
        stamp=STATE/'checked'
        if not manual and stamp.exists() and 0<=time.time()-stamp.stat().st_mtime<86400:return
        if not manual and not idle():return report('Waiting for voice to be idle.')
        if command(['nmcli','-t','-f','STATE','general']).stdout.strip().split(' ')[0]!='connected':
            return report('Offline. Connect Ethernet, USB tethering or Wi-Fi to check Debian.')
        cards=devices()
        report('Checking signed Debian indexes.')
        if command(APT+['--error-on=any','update'],240).returncode:return report('Could not refresh Debian. Check network and system clock.')
        if not idle():return report('Indexes refreshed. Package installs deferred during voice use.')
        selected=packages(cards)
        installed=Path('/etc/thomos-installed').is_file()
        if installed:
            plan=command(APT+['-s','upgrade'],120)
            if plan.returncode:return report('Could not plan updates. Check APT in recovery.')
            selected+=re.findall(r'^Inst ([a-z0-9.+:-]+) .*Debian-Security[^\n]*$',plan.stdout,re.M)
        if selected:
            if shutil.disk_usage('/').free<(2*1024**3 if installed else 350*1024**2):return report('Not enough space for package updates.')
            if not idle():return report('Packages deferred until idle.')
            if command(APT+['--no-remove','--no-install-recommends','-y','install']+sorted(set(selected)),1200).returncode:
                return report('Debian package check failed. Existing offline firmware retained.')
        stamp.touch()
        report('Debian checked. '+('BCM43228 offline firmware present. ' if any(v=='14e4' and (d=='4359' or s=='0607') for v,d,s,_ in cards) and all((FW/n).is_file() for n in B43) else '')+'Packages checked: '+str(len(set(selected)))+'. No automatic reboot.')

if __name__=='__main__':
    if '--boot' in sys.argv:start()
    elif '--details' in sys.argv:
        print('Wireless devices:',devices())
        print('BCM43228 firmware:',all((FW/n).is_file() for n in B43))
        print('HDA power save:',read(SYS/'module/snd_hda_intel/parameters/power_save') or 'not active')
        print('Updates:',read(STATE/'last') or 'not checked')
    else:
        try:update('--auto' not in sys.argv)
        except (OSError,subprocess.TimeoutExpired) as exc:
            print('Update deferred:',type(exc).__name__)
