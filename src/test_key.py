"""Offline test-key handoff. Never log values or send network requests."""
import fcntl
import hmac
import os
from pathlib import Path
import stat
import sys
import tempfile
import time
from contextlib import contextmanager

USB = Path("/run/live/medium/JARVIS.KEY")
SAVED = Path.home()/".config/jarvis/test-key"
INSTALLED = Path("/etc/thomos-installed")
LIMIT = 65536


def _value(raw):
    if isinstance(raw, str):
        raw = raw.encode()
    if not isinstance(raw, bytes) or len(raw)>LIMIT:
        return b""
    data = raw.strip()
    return data if 0<len(data)<=4096 and all(33<=byte<=126 for byte in data) else b""


def _read(path, private=True):
    try:
        if path.parent.resolve()!=path.parent:
            return b""
        with os.fdopen(os.open(path,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK),"rb") as src:
            info=os.fstat(src.fileno())
            if not stat.S_ISREG(info.st_mode) or info.st_size>LIMIT:
                return b""
            if private and (info.st_uid!=os.getuid() or info.st_mode & 0o077 or info.st_nlink!=1):
                return b""
            return _value(src.read(LIMIT+1))
    except OSError:
        return b""


@contextmanager
def _locked(path):
    fd=os.open(path.parent/"voice-key.lock",os.O_CREAT|os.O_RDWR|os.O_NOFOLLOW,0o600)
    try:
        fcntl.flock(fd,fcntl.LOCK_EX)
        yield
    finally:
        os.close(fd)


def _flag(path):
    return path.parent/"voice-key-rejected"


def _install(path, data):
    if not data:
        return False
    with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as tmp:
        try:
            tmp.write(data)
            tmp.flush()
            os.replace(tmp.name,path)
        finally:
            Path(tmp.name).unlink(missing_ok=True)
    _flag(path).unlink(missing_ok=True)
    return True


def restore(runtime):
    if not INSTALLED.is_file():return restore_usb(runtime)
    path=Path(runtime)
    with _locked(path):
        if _flag(path).exists():return False
        return bool(_read(path)) or _install(path,_read(SAVED))


def replace_validated(runtime,key):
    path=Path(runtime)
    with _locked(path):
        if INSTALLED.is_file():
            SAVED.parent.mkdir(parents=True,mode=0o700,exist_ok=True)
            if SAVED.parent.resolve()!=SAVED.parent:raise OSError("Invalid key folder")
            _install(SAVED,key)
        return _install(path,key)


def restore_usb(runtime):
    """Use a padded, read-only live-media key once per boot. Never write to USB."""
    path=Path(runtime)
    try:
        if not USB.is_file() or not (os.statvfs(USB.parent).f_flag & os.ST_RDONLY):
            return False
        with _locked(path):
            checked=path.parent/"voice-key-usb-checked"
            if checked.exists() or _flag(path).exists():
                return False
            checked.touch(mode=0o600)
            return not path.exists() and _install(path,_read(USB,private=False))
    except OSError:
        return False


def rejected(key, runtime):
    """Call only on definitive authentication rejection. Ignore a late failure for a replaced key."""
    path=Path(runtime)
    failed=_value(key)
    if not failed:
        return False
    with _locked(path):
        active=hmac.compare_digest(failed,_read(path))
        saved=hmac.compare_digest(failed,_read(SAVED))
        if saved:
            try:
                SAVED.unlink(missing_ok=True)
            except OSError:
                # Refuse subsequent automatic restores this boot even on a read-only home.
                pass
        if active or (saved and not path.exists()):
            _flag(path).touch(mode=0o600)
            if active:
                path.unlink(missing_ok=True)
            return True
    return False


def _launch(action, path):
    if action=="replace":
        data=_value(sys.stdin.buffer.read(LIMIT+1))
        with _locked(path):
            if not _install(path,data):
                raise SystemExit("No valid test key received.")
    elif action=="restore":
        with _locked(path):
            if _flag(path).exists():
                return "rejected"
            if _install(path,_read(SAVED)) or _read(path):
                return "ready"
            return "missing"
    elif action=="mute":
        with _locked(path):
            path.unlink(missing_ok=True)
    else:
        raise SystemExit("Use restore, replace or mute.")


if __name__=="__main__":
    path=Path("/run/user")/str(os.getuid())/"voice-key"
    for _ in range(45):
        if path.parent.is_dir():
            break
        time.sleep(1)
    else:
        raise SystemExit("Kiosk runtime is unavailable.")
    result=_launch(sys.argv[1],path)
    if result:
        print(result)
