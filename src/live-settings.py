"""Opt-in live USB preferences. Never discover a target by a global label lookup."""
import json
import os
from pathlib import Path
import pwd
import runpy
import stat
import subprocess
import sys
import tempfile
from contextlib import contextmanager

BASE=Path(__file__).resolve().parent
PREFS=BASE/"pilot-settings.py"
MEDIUM=Path("/run/live/medium")
HOME=Path("/home/voice")
STAMP=Path("/run/live-settings/medium")
FILE="jarvis-preferences.json"


def require(ok, reason):
    if not ok:
        raise RuntimeError(reason)


def output(*args):
    return subprocess.check_output(args, timeout=8, text=True).strip()


def block(node):
    path=Path("/dev")/node.name
    info=path.lstat()
    dev=(node/"dev").read_text().strip()
    require(stat.S_ISBLK(info.st_mode) and
            f"{os.major(info.st_rdev)}:{os.minor(info.st_rdev)}"==dev,
            "USB block device changed.")
    return path


def metadata(path):
    p=subprocess.run(["blkid","-p","-o","export","-s","TYPE","-s","LABEL","-s","UUID",str(path)],
                     text=True,capture_output=True,timeout=6)
    if p.returncode==2:
        return {}
    require(p.returncode==0,"Could not identify USB filesystem.")
    return dict(line.split("=",1) for line in p.stdout.splitlines() if "=" in line)


def select(medium):
    """Follow the boot device to its own disk, and inspect only its direct partitions."""
    disk=medium.parent if (medium/"partition").is_file() else medium
    require(any((p/"subsystem").resolve().name=="usb" for p in disk.parents),
            "Live medium lacks a physical USB parent.")
    require(output("lsblk","-dnro","TYPE,TRAN",str(block(disk))).split()==["disk","usb"],
            "Live medium is not a USB disk.")
    found=[]
    for part in disk.iterdir():
        if part==medium or part.is_symlink() or not (part/"partition").is_file():
            continue
        path=block(part)
        tags=metadata(path)
        if tags.get("LABEL")=="JARVIS_PREF":
            found.append((part,path,tags))
    require(len(found)==1,"Expected one JARVIS_PREF partition on the live USB.")
    part,path,tags=found[0]
    require(tags.get("TYPE") in ("ext4","vfat") and tags.get("UUID"),
            "Expected ext4 or FAT with a filesystem ID.")
    require((part/"ro").read_text().strip()=="0" and not any((part/"holders").iterdir()),
            "Settings partition is read-only or in use.")
    dev=(part/"dev").read_text().strip()
    require(dev not in (line.split()[2] for line in Path("/proc/self/mountinfo").read_text().splitlines()),
            "Settings partition is already mounted.")
    # Linux diskseq changes on hotplug, even if /dev/sdX and UUID are reused.
    identity=[(disk/"diskseq").read_text().strip(),dev,tags["UUID"]]
    return path,tags["TYPE"],identity


def target():
    flags=Path("/proc/cmdline").read_text().split()
    require("boot=live" in flags and "jarvis.settings" in flags,"Live settings not requested.")
    require(not any(option.split("=")[0] in ("persistence","persistent") for option in flags),
            "Full live persistence cannot be combined with preferences.")
    require(HOME.resolve(strict=True)==HOME and output("findmnt","-nro","FSTYPE","-T",str(HOME)) in
            ("overlay","tmpfs","ramfs"),"Live user home must be temporary.")
    for relative in (".jarvis-history/layout.sqlite",".jarvis-events/inbox.sqlite"):
        path=HOME/relative
        require(path.resolve()==path and not path.parent.is_mount() and not path.is_mount(),
                "Unexpected settings path.")
    number=output("findmnt","-nro","MAJ:MIN","-M",str(MEDIUM))
    require(number.count(":")==1 and all(s.isdecimal() for s in number.split(":")),
            "Missing direct live boot mount.")
    medium=(Path("/sys/dev/block")/number).resolve(strict=True)
    return select(medium)


@contextmanager
def mounted(path,fs,identity,write):
    options="nosuid,nodev,noexec,nosymfollow,"+("rw" if write else "ro")
    if fs=="ext4" and not write:
        options+=",noload"
    if fs=="vfat":
        options+=",umask=0077"
    # Use the verified open partition descriptor, not a replaceable by-label link.
    fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW|os.O_CLOEXEC)
    try:
        require(target()==(path,fs,identity),"USB changed before mount.")
        folder=tempfile.mkdtemp(dir=STAMP.parent)
        try:
            subprocess.run(["mount","-i","--no-canonicalize","-t",fs,"-o",options,
                            f"/proc/self/fd/{fd}",folder],check=True,pass_fds=(fd,),timeout=12)
            try:
                require(output("findmnt","-nro","MAJ:MIN","-M",folder)==identity[1],
                        "Unexpected settings mount.")
                yield Path(folder)
            finally:
                subprocess.run(["umount",folder],check=True,timeout=12)
        finally:
            # Never recursively clean a directory that may still be mounted.
            os.rmdir(folder)
    finally:
        os.close(fd)


def transfer(action,raw=b""):
    user=pwd.getpwnam("voice")
    require(Path(user.pw_dir)==HOME and user.pw_uid!=0,"Unexpected voice account.")
    return subprocess.run(["/usr/bin/python3","-EsB",str(PREFS),action],input=raw,
            stdout=subprocess.PIPE,check=True,timeout=10,user=user.pw_uid,
            group=user.pw_gid,extra_groups=[],cwd=BASE,env={"HOME":str(HOME),"PATH":"/usr/bin:/bin"}).stdout


def clean(raw):
    data=runpy.run_path(str(PREFS))["decode"](raw)
    return (json.dumps(data,sort_keys=True)+"\n").encode()


def load(folder):
    path=folder/FILE
    try:
        info=path.lstat()
    except FileNotFoundError:
        return
    require(stat.S_ISREG(info.st_mode) and info.st_size<=16384,"Invalid settings file.")
    with path.open("rb") as file:
        transfer("import",clean(file.read(16385)))


def save(folder,data):
    with tempfile.NamedTemporaryFile(dir=folder,delete=False) as f:
        try:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
            os.replace(f.name,folder/FILE)
        finally:
            Path(f.name).unlink(missing_ok=True)
    fd=os.open(folder,os.O_DIRECTORY|os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def main(mode):
    require(mode in ("load","save"),"Expected load or save.")
    path,fs,identity=target()
    stamp=json.dumps(identity)
    if mode=="load":
        STAMP.unlink(missing_ok=True)
        with mounted(path,fs,identity,False) as folder:
            load(folder)
        STAMP.write_text(stamp)
    else:
        require(STAMP.read_text()==stamp,"The original live USB is no longer present.")
        data=clean(transfer("export"))
        with mounted(path,fs,identity,True) as folder:
            save(folder,data)
        STAMP.unlink()
    print("Live USB preferences",mode,"complete.")


if __name__=="__main__":
    try:
        main(sys.argv[1])
    except RuntimeError as exc:
        raise SystemExit(str(exc))
    except (OSError,ValueError,subprocess.SubprocessError,KeyError,IndexError):
        raise SystemExit("Live USB preference transfer failed. Check the USB partition and settings format.")
