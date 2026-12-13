#!/usr/bin/python3 -I
"""Offline signed VoiceLab app updates. This installer never runs payload scripts as root."""
import ast
import base64
import fcntl
import hashlib
import http.client
import json
import os
from pathlib import Path
import pwd
import re
import stat
import subprocess
import sys
import tempfile
import time

ROOT = Path("/var/lib/voice-release")
APP = Path("/opt/voice")
SCREEN = Path("/usr/local/bin/voice-screen")
PUBLIC = Path("/etc/voice-release.pem")
REPORT = Path("/run/voice-release.json")
ALLOWED = frozenset("reflection.py health.py agent.py wake.py companion.py dictation.py indicator.js home.html screen "
                    "faces.py onboarding.py setup.html boot.html cities.gz boot.png wifi_bridge.py brands.py brands.gz artwork.py vault.py test_key.py stock.py slides.py windows.py panel_browser.py online_icons.py records.py widgets.py word_shapes.py shape_dictionary.py layout_memory.py forms.py media.py charts.py chart.html lab.py events.py board.py journal.py board-cards.md board.html".split())
MAX_BYTES = 8*1024*1024


def atomic(path,data,mode=0o600):
    with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as tmp:
        tmp.write(data)
        os.fchmod(tmp.fileno(),mode)
        os.fsync(tmp.fileno())
    os.replace(tmp.name,path)
    folder=os.open(path.parent,os.O_RDONLY)
    try:
        os.fsync(folder)
    finally:
        os.close(folder)


def device():
    path=ROOT/"device.json"
    return json.loads(path.read_text()) if path.exists() else None


def version():
    path=ROOT/"version"
    return int(path.read_text()) if path.exists() else 0


def enroll(name,role):
    if not re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,39}",name) or role not in ("pilot","stable"):
        raise ValueError("Invalid device ID or role")
    identity=dict(device=name,role=role)
    if device():
        if identity!=device():raise ValueError("Already enrolled under a different identity")
        return
    if (ROOT/"transaction").exists():raise ValueError("Recover the pending transaction first")
    private=ROOT/"device.key"
    if not private.exists():
        atomic(private,subprocess.check_output(["openssl","genpkey","-algorithm","EC","-pkeyopt",
               "ec_paramgen_curve:P-256"],timeout=20))
    atomic(ROOT/"device.pub",subprocess.check_output(["openssl","pkey","-in",private,"-pubout"],timeout=10))
    atomic(ROOT/"device.json",json.dumps(identity).encode())
    report(name,"enrolled",f"Enrolled for {role} updates.")


def canonical(value):
    return json.dumps(value,sort_keys=True,separators=(",",":")).encode()


def payload_id(body):
    return hashlib.sha256(canonical({k:body[k] for k in ("version","files")})).hexdigest()


def check_receipt(envelope,public):
    data=envelope["receipt"]
    signature=base64.b64decode(envelope["signature"],validate=True)
    with tempfile.TemporaryDirectory() as folder:
        sig=Path(folder)/"sig"
        sig.write_bytes(signature)
        subprocess.run(["openssl","dgst","-sha256","-verify",public,"-signature",sig],
                       input=canonical(data),check=True,capture_output=True,timeout=10)
    return data


def check_pilot(body,envelope,public,pilot):
    proof=check_receipt(envelope,public)
    if not (proof["device"]==pilot and proof["role"]=="pilot" and proof["state"]=="installed"
            and proof["recovery"] is True and proof["version"]==body["version"]
            and proof["payload"]==payload_id(body)):
        raise ValueError("No matching successful pilot recovery and reinstall")


def check_stage(body):
    identity=device()
    if not identity and "stage" not in body:return
    if not identity or body.get("stage")!=identity["role"] or identity["device"] not in body["targets"]:
        raise ValueError("Package not targeted to this enrollment")
    if not isinstance(body["targets"],list):raise ValueError("Invalid targets")
    if identity["role"]=="pilot":
        if body["targets"]!=[identity["device"]]:raise ValueError("Select exactly one pilot")
    else:
        # The release authority countersigns the pinned pilot public key and
        # evidence. A receipt for any other version or file cannot qualify.
        if body["pilot"] in body["targets"]:raise ValueError("Pilot cannot be a stable target")
        with tempfile.TemporaryDirectory(dir=ROOT) as folder:
            key=Path(folder)/"pilot.pub"
            key.write_text(body["pilot_key"])
            check_pilot(body,body["proof"],key,body["pilot"])


def report(key,state,detail,payload="",recovery=False):
    identity=device()
    if identity:
        receipt=dict(**identity,state=state,version=version(),at=int(time.time()),payload=payload,recovery=recovery)
        signed=subprocess.check_output(["openssl","dgst","-sha256","-sign",ROOT/"device.key"],
                                       input=canonical(receipt),timeout=10)
        atomic(ROOT/"receipt.json",canonical(dict(receipt=receipt,signature=base64.b64encode(signed).decode())))
        detail=f"{identity['device']} ({identity['role']}, v{version()}). "+detail
        key=identity["device"]+":"+key
    data=json.dumps(dict(id=f"{key}:{state}",state=state,detail=detail)).encode()
    atomic(ROOT/"report.json",data)
    atomic(REPORT,data,0o644)
    print(detail,flush=True)


def verified(raw,signature):
    # Verify the exact bytes, then use those same bytes, with no archive extraction.
    with tempfile.TemporaryDirectory(dir=ROOT) as folder:
        sig=Path(folder)/"signature"
        sig.write_bytes(signature)
        subprocess.run(["openssl","dgst","-sha256","-verify",str(PUBLIC),"-signature",str(sig)],
                       input=raw,capture_output=True,check=True,timeout=10)
    body=json.loads(raw)
    check_stage(body)
    number=body["version"]
    if type(number) is not int or not 0<number<2**63:
        raise ValueError("Invalid version")
    files=body["files"]
    if not isinstance(files,dict) or not files or not set(files)<=ALLOWED:
        raise ValueError("Unexpected target")
    decoded={}
    for name,content in files.items():
        data=base64.b64decode(content,validate=True)
        if not data.strip():
            raise ValueError("Empty file")
        if name.endswith(".py"):
            ast.parse(data,filename=name)
        if name in ("indicator.js","screen"):
            subprocess.run(["node","--check","-"],input=data,capture_output=True,check=True,timeout=10)
        decoded[name]=data
    return number,decoded


def read(port,path):
    conn=http.client.HTTPConnection("127.0.0.1",port,timeout=2)
    try:
        conn.request("GET",path)
        response=conn.getresponse()
        return response.read(65536) if response.status==200 else b""
    finally:
        conn.close()


def idle():
    try:
        live=read(8090,"/status")
        uid=pwd.getpwnam("voice").pw_uid
        rt=Path(f"/run/user/{uid}")
        seen=rt/"voice-active"
        return (live in (b"sleep",b"off") and (not seen.exists() or time.time()-seen.stat().st_mtime>60)
                and (rt/"voice-monitor").stat().st_mtime > time.time()-15)
    except (OSError,http.client.HTTPException,KeyError):
        return False


def restart():
    # User services, when present, run under the unprivileged kiosk account.
    uid=pwd.getpwnam("voice").pw_uid
    marker=Path(f"/run/user/{uid}/voice-monitor")
    previous=marker.lstat().st_ino if marker.exists() else None
    ctl=["runuser","-u","voice","--","env",f"XDG_RUNTIME_DIR=/run/user/{uid}","systemctl","--user"]
    services=["jarvis-live.service","jarvis-illustrations.service"]
    separate=all(subprocess.run(ctl+["is-active","--quiet",s],timeout=5).returncode==0 for s in services)
    cmd=ctl+["restart",*services] if separate else ["systemctl","restart","getty@tty1.service"]
    subprocess.run(cmd,check=True,timeout=40)
    return marker,previous


def healthy(identity):
    marker,previous=identity
    deadline=time.monotonic()+50
    consecutive=0
    while time.monotonic()<deadline:
        time.sleep(1)
        try:
            ok=(marker.lstat().st_ino!=previous and marker.lstat().st_mtime>time.time()-15
                and read(8090,"/status") in (b"sleep",b"off",b"talk",b"listen",b"wait")
                and isinstance(json.loads(read(8090,"/visual"))["state"],str)
                and "Browser" in json.loads(read(9222,"/json/version"))
                and bool(read(8091,"/")))
        except (ValueError,TypeError,KeyError,OSError,http.client.HTTPException):
            ok=False
        consecutive=consecutive+1 if ok else 0
        if consecutive>=4:
            return True
    return False


def destination(name):
    if name not in ALLOWED:
        raise ValueError("Unexpected target")
    return SCREEN if name=="screen" else APP/name


def recover(rehearsal=False):
    marker=ROOT/"transaction"
    info=json.loads(marker.read_text())
    for name,mode in info["restore"].items():
        dst=destination(name)
        if mode is None:
            dst.unlink(missing_ok=True)
        else:
            atomic(dst,(ROOT/"backup"/name).read_bytes(),mode)
    atomic(ROOT/"version",str(info["before"]).encode())
    try:
        ok=healthy(restart())
    except (OSError,subprocess.SubprocessError):
        ok=False
    key=info["key"]
    if rehearsal and ok:
        report(key,"rehearsed",f"Pilot release {info['version']} passed startup and recovery. Waiting for idle reinstall.",
               info["payload"],True)
        atomic(ROOT/"rehearsed",key.encode())
        marker.unlink()
        return
    report(key,"rollback",f"Release {info['version']} rolled back. Previous app health check "
           +("passed." if ok else "failed. Administrator attention needed."),info.get("payload",""),ok)
    atomic(ROOT/"rejected",key.encode())
    marker.unlink()


def process(raw,signature):
    key=hashlib.sha256(raw+signature).hexdigest()
    rejected=ROOT/"rejected"
    if rejected.exists() and rejected.read_text()==key:
        return
    try:
        if len(raw)>MAX_BYTES or len(signature)>4096:
            raise ValueError("Package too large")
        number,files=verified(raw,signature)
    except (OSError,KeyError,TypeError,ValueError,SyntaxError,subprocess.SubprocessError) as exc:
        reason="signature" if isinstance(exc,subprocess.CalledProcessError) and exc.cmd[0]=="openssl" else "package"
        report(key,"failed",f"Update {key[:10]} rejected. Invalid {reason}. No files changed.")
        atomic(rejected,key.encode())
        return
    old=version()
    if number<=old:
        return
    payload=payload_id(json.loads(raw))
    pilot=(device() or {}).get("role")=="pilot"
    rehearsed=ROOT/"rehearsed"
    ready=ROOT/"ready"
    if not ready.exists() or ready.read_text()!=key:
        report(key,"ready",f"Signed release {number} available. Waiting for idle time.",payload)
        atomic(ready,key.encode())
        return
    if not idle():
        return
    backup=ROOT/"backup"
    backup.mkdir(exist_ok=True,mode=0o700)
    original={}
    for name in files:
        dst=destination(name)
        if dst.is_symlink():
            raise ValueError("Refusing a symlink installation target.")
        original[name]=stat.S_IMODE(dst.stat().st_mode) if dst.exists() else None
        if original[name] is not None:
            atomic(backup/name,dst.read_bytes())
    if not idle():
        return
    marker=ROOT/"transaction"
    atomic(marker,json.dumps(dict(key=key,version=number,before=old,restore=original,payload=payload)).encode())
    try:
        for name,data in files.items():
            atomic(destination(name),data,0o755 if name in ("agent.py","screen") else 0o644)
        if not healthy(restart()):
            raise RuntimeError("Smoke test failed")
        if pilot and (not rehearsed.exists() or rehearsed.read_text()!=key):
            recover(rehearsal=True)
            return
        atomic(ROOT/"version",str(number).encode())
        report(key,"installed",f"Signed release {number} installed. Voice, visual, board and browser checks passed.",payload,pilot)
        marker.unlink()
    except Exception:
        recover()
        return


CONFIG=Path('/etc/thomos-release-url')
PILOT_KEY=Path('/etc/thomos-pilot-key')
HOSTS=Path('/etc/thomos-hosts')
SSH=Path('/usr/local/lib/thomos/ssh')
INBOX='ssh://git@ssh.github.com:443/hooperalex/thomos-proposals-001.git'

def trusted(path):
    return path.is_file() and not path.is_symlink() and path.stat().st_uid==0 and not path.stat().st_mode&0o022

def fetch():
    if not all(map(trusted,(CONFIG,PUBLIC))) or device():return
    base=CONFIG.read_text().strip().rstrip('/')
    if not re.fullmatch(r'https://[a-zA-Z0-9.-]+(?:/[A-Za-z0-9._-]+)*',base):return
    stamp=ROOT/'checked'
    if stamp.exists() and 0<=time.time()-stamp.stat().st_mtime<1800:return
    inbox=ROOT/'inbox'
    def download(ext,limit):
        result=subprocess.run(['curl','-q','-fsSL','--max-time','25','--proto','=https',
            '--proto-redir','=https','--max-filesize',str(limit),base+'/release.'+ext],
            capture_output=True,timeout=30,check=True)
        if not 0<len(result.stdout)<=limit:raise ValueError('Download size')
        return result.stdout
    sig=download('sig',4096)
    if not (inbox/'release.sig').exists() or not (inbox/'release.json').exists() or (inbox/'release.sig').read_bytes()!=sig:
        raw=download('json',MAX_BYTES)
        number,_=verified(raw,sig)
        if number>version():
            atomic(inbox/'release.json',raw)
            atomic(inbox/'release.sig',sig)
    stamp.touch()

def push(kind,diff):
    # Build a fresh tree containing a single reviewed expression, never git-add a workspace.
    identity=hashlib.sha256(diff.encode()).hexdigest()[:24]
    done=ROOT/('shared-'+identity)
    if done.exists():return
    ssh=SSH if SSH.is_file() else Path('/usr/bin/ssh')
    env=dict(PATH='/usr/bin:/bin',HOME='/nonexistent',GIT_CONFIG_NOSYSTEM='1',
             GIT_TERMINAL_PROMPT='0',GIT_SSH_VARIANT='ssh',
             GIT_SSH_COMMAND=f'{ssh} -F /dev/null -i {PILOT_KEY} -o IdentitiesOnly=yes -o BatchMode=yes -o ConnectTimeout=8 -o StrictHostKeyChecking=yes -o UserKnownHostsFile={HOSTS}')
    with tempfile.TemporaryDirectory(dir=ROOT) as repo:
        def git(*args):
            subprocess.run(['git',*args],cwd=repo,env=env,check=True,timeout=25,capture_output=True)
        git('init','-q')
        (Path(repo)/'proposal.diff').write_text(diff)
        git('add','proposal.diff')
        git('-c','user.name=ThomOS','-c','user.email=pilot@localhost','commit','-qm',kind)
        git('push',INBOX,'HEAD:refs/heads/review/'+kind+'-'+identity)
    done.touch()

def share():
    if not trusted(PILOT_KEY) or PILOT_KEY.stat().st_mode&0o077 or not trusted(HOSTS):return
    # Only the root-owned packaged rules may decide which bytes leave this device.
    rules=APP/'reflection.py'
    if not trusted(rules) or APP.is_symlink() or APP.stat().st_uid or APP.stat().st_mode&0o022:return
    import difflib
    # Parse literal data only. Never run application Python as root.
    tree=ast.parse(rules.read_bytes())
    table=next(ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign)
               and isinstance(n.targets[0],ast.Name) and n.targets[0].id=='RULES')
    folder=Path('/run/user')/str(pwd.getpwnam('voice').pw_uid)
    for kind in ('browser_timeout','speaker_stall','camera_pressure'):
        if kind not in table:continue
        flag=folder/('thomos-'+kind)
        if flag.is_symlink() or not flag.is_file():continue
        name,old,new=table[kind]
        if name not in ('agent.py','health.py') or not trusted(APP/name):continue
        if (APP/name).read_text().count(old)!=1:continue
        diff=''.join(difflib.unified_diff([old+'\n'],[new+'\n'],fromfile=name,tofile=name,n=0))
        push(kind,diff)

def online():
    if not Path('/etc/thomos-installed').is_file() or not idle():return
    for action in (fetch,share):
        try:action()
        except Exception as err:
            print(action.__name__,'deferred',type(err).__name__,flush=True)


def tick():
    if (ROOT/"transaction").exists():
        recover()
        return
    if not REPORT.exists() and (ROOT/"report.json").exists():
        atomic(REPORT,(ROOT/"report.json").read_bytes(),0o644)
    online()
    bundle=ROOT/"inbox"/"release.json"
    sig=bundle.with_suffix(".sig")
    if not all(p.is_file() for p in (PUBLIC,bundle,sig)):
        return
    for path in (ROOT,ROOT/"inbox",PUBLIC,bundle,sig):
        if path.is_symlink() or path.stat().st_uid!=0 or path.stat().st_mode&0o022:
            raise ValueError("Unsafe release path or ownership")
    with bundle.open("rb") as f, sig.open("rb") as s:
        process(f.read(MAX_BYTES+1),s.read(4097))


def timer():
    unit=Path("/etc/systemd/system/voice-release.service")
    atomic(unit,b"""[Unit]
Description=Check signed ThomOS app releases
After=local-fs.target

[Service]
Type=oneshot
ExecStart=/usr/local/sbin/voice-release tick
TimeoutStartSec=5min
PrivateTmp=yes
ProtectHome=read-only
UMask=0077
""",0o644)
    atomic(unit.with_suffix(".timer"),b"""[Unit]
Description=Periodically check for signed VoiceLab updates

[Timer]
OnBootSec=2min
OnUnitInactiveSec=2min
AccuracySec=10s

[Install]
WantedBy=timers.target
""",0o644)
    subprocess.run(["systemctl","daemon-reload"],check=True)
    subprocess.run(["systemctl","enable","--now","voice-release.timer"],check=True)


def main():
    if len(sys.argv)==5 and sys.argv[1]=="pack":
        # Packaging needs no root privileges. Keep signing on the administrator's machine.
        src=Path(sys.argv[3])
        files={n:base64.b64encode((src/n).read_bytes()).decode() for n in ALLOWED if (src/n).is_file()}
        raw=json.dumps(dict(version=int(sys.argv[2]),files=files),sort_keys=True).encode()
        if not files or len(raw)>MAX_BYTES:
            raise SystemExit("Invalid application payload")
        with open(sys.argv[4],"xb") as out:
            out.write(raw)
        return
    enrolling=len(sys.argv)==4 and sys.argv[1]=="enroll"
    if os.geteuid()!=0 or (not enrolling and sys.argv[1:] not in (["tick"],["install-timer"])):
        raise SystemExit("Use pack VERSION SOURCE OUTPUT or, as root, install-timer, tick or enroll ID pilot|stable")
    os.environ["PATH"]="/usr/sbin:/usr/bin:/sbin:/bin"
    ROOT.mkdir(mode=0o700,exist_ok=True)
    (ROOT/"inbox").mkdir(mode=0o700,exist_ok=True)
    with (ROOT/"lock").open("a") as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        if enrolling:enroll(*sys.argv[2:])
        elif sys.argv[1]=="install-timer":timer()
        else:tick()


if __name__=="__main__":
    main()
