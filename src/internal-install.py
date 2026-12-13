#!/usr/bin/python3 -I
"""Install ThomOS from local USB. Only explicitly confirmed whole-disk mode formats."""
import argparse
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import time

MEDIUM=Path("/run/live/medium")
FILES=("vmlinuz","initrd.img","filesystem.squashfs")
ESP_TYPE="c12a7328-f81f-11d2-ba4b-00a0c93ec93b"
LINUX_TYPE="0fc63daf-8483-4772-8e79-3d69d8477de4"
LOADER=r"\EFI\Jarvis\bootx64.efi"
LABEL="Jarvis Assistant"
FLAGS="rw noresume quiet loglevel=3 jarvis.internal"


def require(ok,message):
    if not ok:raise ValueError(message)


def run(*argv):
    return subprocess.check_output(argv,text=True,env={"PATH":"/usr/sbin:/usr/bin:/sbin:/bin","LC_ALL":"C"}).strip()


def plan(rows,source,target,esp,cmdline):
    """Pure preflight used by both the CLI and offline fixtures."""
    require("boot=live" in cmdline and "jarvis.internal" not in cmdline,"Install only from the tested USB.")
    bypath={row["path"]:row for row in rows}
    require(len({source,target,esp})==3 and all(k in bypath for k in (source,target,esp)),
            "Supply three distinct kernel device paths, including the USB source.")
    src,dst,efi=(bypath[k] for k in (source,target,esp))
    def disk(row):
        parent=row.get("pkname")
        return bypath["/dev/"+Path(parent).name] if parent else row
    drive=disk(dst)
    require(disk(src)["tran"]=="usb" and disk(src)!=drive,"Live medium is not an independent USB.")
    require(drive==disk(efi) and drive["type"]=="disk" and drive["pttype"]=="gpt"
            and drive["tran"] in ("sata","ata","nvme") and not drive["rm"] and not drive["ro"],
            "Select partitions on the same fixed internal GPT SATA or NVMe disk.")
    for row,fs,kind in ((dst,"ext4",LINUX_TYPE),(efi,"vfat",ESP_TYPE)):
        require(row["type"]=="part" and row["fstype"]==fs and row["parttype"].lower()==kind,
                "Expected a dedicated ext4 Linux partition and a separate FAT EFI system partition.")
        require(not row["ro"] and not any(row.get("mountpoints") or []),"Unmount both destination partitions first.")
        require(not any(Path(child.get("pkname") or "").name==Path(row["path"]).name for child in rows),
                "A partition is already in use.")
    uuid=dst["uuid"]
    require(re.fullmatch(r"[0-9A-Fa-f]{8}(?:-[0-9A-Fa-f]{4}){3}-[0-9A-Fa-f]{12}",uuid or "")
            and sum(row.get("uuid")==uuid for row in rows)==1,"Missing or duplicate target UUID.")
    return drive["path"],uuid


def config(uuid):
    return (f"search --no-floppy --fs-uuid --set=root {uuid}\n"
            f"linux /vmlinuz root=UUID={uuid} {FLAGS}\n"
            "initrd /initrd.img\nboot\n")


def order(status):
    match=re.search(r"^BootOrder:\s*([0-9A-Fa-f,]+)$",status,re.M)
    require(match,"Cannot establish existing UEFI boot order.")
    result=match[1].upper().split(",")
    require(all(re.fullmatch("[0-9A-F]{4}",entry) for entry in result),"Invalid BootOrder.")
    return result


def entry(status):
    ids=[num.upper() for num,line in re.findall(r"^Boot([0-9A-Fa-f]{4})\*?\s+(.+)$",status,re.M)
         if line.startswith(LABEL) and LOADER.casefold() in line.casefold()]
    require(len(ids)==1,"Cannot uniquely identify the Jarvis firmware entry.")
    return ids[0]


def confirm(text):
    require(sys.stdin.isatty() and input(f"Type exactly {text}\n> ")==text,"Cancelled.")


def reorder(old,new):
    require(order(run("efibootmgr"))==old,"Boot order changed. Inspect firmware before continuing.")
    run("efibootmgr","--bootorder",",".join(new))
    require(order(run("efibootmgr"))==new,"Firmware did not preserve the requested order.")


def make_default(cmdline):
    require("jarvis.internal" in cmdline and (Path("/etc/thomos-installed").is_file() or (MEDIUM/"jarvis-live/filesystem.squashfs").is_file()),
            "First test the internal installation from the firmware boot menu.")
    status=run("efibootmgr","-v")
    boot=entry(status)
    old=order(status)
    require(re.search(r"^BootCurrent:\s*"+boot+"$",status,re.M|re.I) and boot in old,
            "Current boot must match the tested Jarvis loader.")
    if old[0]==boot:
        print("Jarvis is already first.")
        return
    print("Existing boot order:",",".join(old))
    confirm("MAKE JARVIS DEFAULT "+boot)
    reorder(old,[boot]+[i for i in old if i!=boot])


@contextmanager
def mounted(device,path,fs,write=False):
    # Keep mounts outside self-cleaning temporary trees. A failed unmount
    # must never let recursive temporary-directory cleanup touch a disk.
    path=Path(tempfile.mkdtemp(prefix=path.name+"-",dir="/run"))
    options=("rw" if write else "ro,noload" if fs=="ext4" else "ro")+",nodev,nosuid,noexec"
    run("mount","-i","-t",fs,"-o",options,device,path)
    try:yield path
    finally:
        run("umount",path)
        path.rmdir()


def check_empty(data,efi):
    for item in data.iterdir():
        require(item.name=="lost+found" and not item.is_symlink() and item.is_dir() and not any(item.iterdir()),
                "The dedicated ext4 partition must be empty.")
    require((efi/"EFI").is_dir() and not (efi/"EFI/Jarvis").exists(),
            "Expected an existing EFI directory without a Jarvis loader.")


def copy_checked(source,target):
    def digest(path):
        with path.open("rb") as f:
            return hashlib.file_digest(f,"sha256").digest()
    with source.open("rb") as src,target.open("xb") as dst:
        shutil.copyfileobj(src,dst,1024*1024)
        dst.flush()
        os.fsync(dst.fileno())
    require(digest(source)==digest(target),"Copy verification failed.")


def inventory(target,esp,cmdline):
    source=run("findmnt","-rn","--mountpoint",MEDIUM,"-o","SOURCE")
    fields="PATH,PKNAME,TYPE,FSTYPE,UUID,PARTTYPE,PTTYPE,RO,RM,TRAN,MOUNTPOINTS"
    rows=json.loads(run("lsblk","-Jlp","-o",fields))["blockdevices"]
    return plan(rows,source,target,esp,cmdline)


def source_layers():
    folder=MEDIUM/"live"
    files=[folder/n for n in FILES]
    files+=sorted(p for p in folder.iterdir() if p.name.lower().endswith(".squashfs") and p.name.lower()!="filesystem.squashfs")
    require(all(p.is_file() and not p.is_symlink() and p.stat().st_size for p in files),"Incomplete live USB.")
    return files

def safe_dir(root,relative,create=False,owner=None):
    p=root
    for part in Path(relative).parts:
        require(part not in ('.','..','/'),"Invalid directory.")
        p=p/part
        if create and not p.exists():
            p.mkdir(mode=0o700 if owner else 0o755)
            if owner:os.chown(p,*owner)
        require(not p.is_symlink() and p.is_dir(),"Unsafe destination directory.")
    return p


def replace_data(path,data,mode,owner=None):
    require(not path.is_symlink() and (not path.exists() or path.is_file()),"Unexpected destination.")
    with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as out:
        temp=Path(out.name)
        try:
            out.write(data)
            if owner:os.fchown(out.fileno(),*owner)
            os.fchmod(out.fileno(),mode)
            out.flush()
            os.fsync(out.fileno())
            os.replace(temp,path)
        finally:temp.unlink(missing_ok=True)


def transfer_key(data):
    pilot=MEDIUM/'PILOT.KEY'
    target=safe_dir(data,'etc',True)/'thomos-pilot-key'
    if not target.exists() and pilot.is_file() and not pilot.is_symlink() and pilot.stat().st_size<1024:
        raw=pilot.read_bytes()
        if raw.startswith(b'-----BEGIN OPENSSH PRIVATE KEY-----'):
            replace_data(target,raw,0o600)
    # Only the private USB carries a key. Never put a secret in the distributable software.
    key=MEDIUM/'JARVIS.KEY'
    if not key.is_file() or key.is_symlink() or key.stat().st_size>4096:return False
    value=key.read_bytes().strip()
    if not (value.startswith(b'sk-') and len(value)>=24 and all(33<=c<=126 for c in value)):return False
    home=safe_dir(data,'home/voice')
    owner=(home.stat().st_uid,home.stat().st_gid)
    require(owner[0]!=0,"Missing voice account.")
    folder=safe_dir(home,'.config/jarvis',True,owner)
    target=folder/'test-key'
    if target.exists() and target.stat().st_size:
        print("Existing saved key retained.")
        return True
    replace_data(target,value,0o600,owner)
    require(target.read_bytes()==value and target.stat().st_uid==owner[0] and target.stat().st_mode&0o777==0o600,"Key copy failed.")
    print("Private key transferred. ThomOS will check it when online.")
    return True


def installed_target(root,uuid):
    marker=root/'etc/thomos-installed'
    return (marker.is_file() and not marker.is_symlink() and marker.resolve().is_relative_to(root.resolve())
            and marker.read_text().strip()==uuid and (root/'opt/voice/agent.py').is_file())


def patch_existing(data,uuid):
    require(installed_target(data,uuid),"Not the selected ThomOS installation.")
    # Copy only this release's firmware additions and app files, never personal data.
    for relative in ('opt/voice/home.html','opt/voice/hotkeys.py','etc/systemd/system/thomos-keys.service',
                     'opt/voice/agent.py','opt/voice/health.py','opt/voice/reflection.py',
                     'etc/voice-release.pem','etc/thomos-release-url','etc/thomos-hosts',
                     'usr/local/sbin/voice-release',
                     'etc/systemd/system/voice-release.timer','etc/systemd/system/voice-release.service',
                     'opt/voice/test_key.py','opt/voice/onboarding.py','opt/voice/wifi_bridge.py',
                     'opt/voice/wifi_drivers.py','opt/voice/setup.html','opt/voice/live-console',
                     'opt/voice/internal-install.py','opt/voice/wlan-files.txt','etc/systemd/system/thomos-wlan.service',
                     'etc/systemd/system/thomos-updates.service','etc/systemd/system/thomos-updates.timer',
                     'etc/NetworkManager/dispatcher.d/90-thomos-online',
                     'etc/NetworkManager/conf.d/thomos-wlan.conf'):
        src=Path('/')/relative
        dst=safe_dir(data,src.parent.relative_to('/'),True)/src.name
        if src.name in ('voice-release.pem','thomos-release-url') and dst.exists():continue
        if src.name in ('agent.py','health.py','reflection.py','home.html') and (data/'var/lib/voice-release/version').exists():continue
        replace_data(dst,src.read_bytes(),0o755 if src.name in ('live-console','agent.py','voice-release','ssh','90-thomos-online') else 0o644)
    ssh=Path('/usr/local/lib/thomos/ssh')
    replace_data(safe_dir(data,'usr/local/lib/thomos',True)/'ssh',(ssh if ssh.exists() else Path('/usr/bin/ssh')).read_bytes(),0o755)
    for target,unit in [('multi-user','thomos-keys.service'),('timers','voice-release.timer'),('multi-user','thomos-wlan.service'),('timers','thomos-updates.timer')]:
        folder=safe_dir(data,'etc/systemd/system/'+target+'.target.wants',True)
        link=folder/unit
        if not link.is_symlink():link.symlink_to('../'+unit)
    fw=Path('/usr/lib/firmware')
    for name in Path('/opt/voice/wlan-files.txt').read_text().splitlines():
        src=fw/name
        require(src.resolve().is_relative_to(fw) and src.is_file(),"Invalid firmware path.")
        folder=safe_dir(data,src.parent.relative_to('/'),True)
        if not (folder/src.name).exists():replace_data(folder/src.name,src.read_bytes(),0o644)
    if not transfer_key(data):print("No test key on USB. Setup will ask if needed.")
    run("sync","-f",data)


def repair(cmdline):
    devices=whole_inventory(cmdline)
    matches=[]
    for drive,(d,parts) in devices.items():
        for part in parts:
            if part['fstype']!='ext4' or not part['uuid']:continue
            with mounted(part['path'],Path('probe'),'ext4') as data:
                if installed_target(data,part['uuid']):matches.append((drive,part))
    require(len(matches)==1,"Need one unmounted ThomOS installation. No changes made.")
    drive,part=matches[0]
    print("Repair Wi-Fi, restore missing key and enable signed updates on",part['path'],devices[drive][0]['model'])
    print("No formatting. The key will be stored locally with user-only permissions.")
    agree("Repair this installation without formatting?")
    require(whole_inventory(cmdline).get(drive)==devices[drive],"Disk changed.")
    with mounted(part['path'],Path('repair'),'ext4',True) as data:patch_existing(data,part['uuid'])
    print("Repair complete. Shut down, remove the USB and start the laptop.")


def populate(data,root,sources,uuid):
    # Read each immutable image, never the live writable overlay or the USB key.
    for layer in sources[2:]:
        print("Installing",layer.name,flush=True)
        with mounted(layer,root/"layer","squashfs") as src:
            run("cp","-a",str(src)+"/.",data)
    for n in ("vmlinuz","initrd.img"):
        link=data/n
        require(link.is_symlink() and not os.path.isabs(os.readlink(link)) and link.resolve().is_relative_to(data.resolve()) and link.is_file(),"Missing installed kernel or initrd.")
    for name in ("agent.py","health.py","kiosk","wifi_bridge.py"):
        require((data/"opt/voice"/name).read_bytes()==(Path("/opt/voice")/name).read_bytes(),"Installed component mismatch: "+name)
    (data/"etc/fstab").write_text(f"UUID={uuid} / ext4 defaults 0 1\n")
    (data/"etc/thomos-installed").write_text(uuid+"\n")
    transfer_key(data)
    run("sync","-f",data)

def whole_inventory(cmdline):
    require("boot=live" in cmdline and "jarvis.internal" not in cmdline,"Boot from USB first.")
    source=run("findmnt","-rn","--mountpoint",MEDIUM,"-o","SOURCE")
    fields="PATH,PKNAME,TYPE,RO,RM,TRAN,MOUNTPOINTS,SERIAL,MODEL,SIZE,FSTYPE,UUID,PARTUUID"
    rows=json.loads(run("lsblk","-Jlpb","-o",fields))["blockdevices"]
    src=next(r for r in rows if r["path"]==source)
    parent=next(r for r in rows if r["path"]==src["pkname"])
    require(parent["tran"]=="usb","Boot medium must be USB.")
    choices={}
    for d in rows:
        if d["type"]!="disk" or d["ro"] or d["rm"] or d["tran"] not in ("sata","ata","nvme") or d==parent or d["size"]<12*1024**3:continue
        if not d["serial"] or not re.fullmatch(r"/dev/(?:sd[a-z]+|nvme[0-9]+n[0-9]+)",d["path"]):continue
        children=[r for r in rows if r["pkname"]==d["path"]]
        if any(r["ro"] or any(r["mountpoints"] or []) or r["type"] not in ("part","disk") for r in [d]+children):continue
        if any(r["pkname"] in {c["path"] for c in children} for r in rows):continue
        choices[d["path"]]=(d,children)
    return choices

def pick(items):
    require(bool(items),"No compatible internal destination. No changes made.")
    if len(items)==1:return items[0][0]
    for number,(_,title) in enumerate(items,1):print(f"  {number}   {title}")
    answer=input("Choose a number, or Enter to cancel: ").strip()
    require(answer in {str(i) for i in range(1,len(items)+1)},"Cancelled.")
    return items[int(answer)-1][0]

def agree(prompt):
    require(sys.stdin.isatty() and input(prompt+"  [y/N]  ").strip().lower() in ("y","yes"),"Cancelled. No changes made.")

def describe(d):
    return f"{d['model'] or 'Internal disk'}   {d['size']/1e9:.1f} GB   {d['path']}"

def heading(text):
    print("\033[2J\033[H\033[1;36m  ThomOS    /    "+text+"\033[0m\n")

def alongside(cmdline):
    heading("Install alongside your existing system")
    options=[]
    for _,(device,parts) in whole_inventory(cmdline).items():
        for esp in parts:
            if esp['fstype']!='vfat':continue
            for part in parts:
                if part['fstype']!='ext4':continue
                try:
                    inventory(part['path'],esp['path'],cmdline)
                    with mounted(part['path'],Path('probe'),'ext4') as data,mounted(esp['path'],Path('probe-efi'),'vfat') as efi:
                        check_empty(data,efi)
                        if shutil.disk_usage(data).free<8*1024**3:continue
                except (ValueError,subprocess.SubprocessError,OSError):continue
                options.append(((part['path'],esp['path']),f"{describe(device)}   {part['path']} ({part['size']/1e9:.1f} GB free partition)   EFI {esp['path']}"))
    require(options,"No empty ext4 partition with 8 GiB free and a matching EFI partition. Nothing was changed.")
    target,esp=pick(options)
    print(next(title for key,title in options if key==(target,esp)))
    install(target,esp,cmdline,True)


def whole(cmdline):
    heading("Install on an entire drive")
    choices=whole_inventory(cmdline)
    require(choices,"No idle fixed SATA/NVMe disk of 12 GiB or larger with a serial number.")
    drive=pick([(path,describe(d)) for path,(d,_) in choices.items()])
    d,children=choices[drive]
    print("  "+describe(d))
    print("  "+str(len(children))+" existing partitions. The USB stays untouched.")
    source_layers()
    require(all(shutil.which(t) for t in ("sfdisk","mkfs.fat","mkfs.ext4","udevadm","grub-mkstandalone","efibootmgr")),"Missing installer utilities.")
    status=run("efibootmgr","-v")
    order(status)

    print("ALL files, partitions and operating systems on",drive,"will be PERMANENTLY LOST.")
    agree("Erase this drive and install ThomOS?")
    require(whole_inventory(cmdline).get(drive)==choices[drive],"Device changed.")
    subprocess.run(["sfdisk","--lock=yes","--wipe","always","--wipe-partitions","always",drive],
        text=True,input="label: gpt\nsize=512MiB,type=U\ntype=L\n",check=True)
    run("udevadm","settle","--timeout=15")
    prefix=drive+("p" if drive[-1].isdigit() else "")
    esp,target=prefix+"1",prefix+"2"
    current,parts=whole_inventory(cmdline)[drive]
    require(current["serial"]==d["serial"] and {r["path"] for r in parts}=={esp,target},"Unexpected partition layout.")
    run("mkfs.fat","-F","32","-n","THOMOS_EFI",esp)
    run("mkfs.ext4","-q","-L","ThomOS",target)
    run("udevadm","settle","--timeout=15")
    with tempfile.TemporaryDirectory(dir="/run") as tmp:
        with mounted(esp,Path(tmp)/"esp","vfat",True) as dest:(dest/"EFI").mkdir()
    install(target,esp,cmdline,True,True)

def install(target,esp,cmdline,apply,whole_disk=False):
    drive,uuid=inventory(target,esp,cmdline)
    number=(Path("/sys/class/block")/Path(esp).name/"partition").read_text().strip()
    require(number.isdecimal(),"Invalid EFI partition number.")
    sources=source_layers()
    status=run("efibootmgr","-v")
    old=order(status)
    if not whole_disk:require(LABEL not in status and LOADER.lower() not in status.lower(),"ThomOS already registered. Use K to repair it.")
    with tempfile.TemporaryDirectory(dir="/run") as temp:
        root=Path(temp)
        cfg=root/"grub.cfg"
        cfg.write_text(config(uuid))
        loader=root/"bootx64.efi"
        run("grub-mkstandalone","-O","x86_64-efi","--locales=","--fonts=","--themes=",
            "--modules=part_gpt fat ext2 search search_fs_uuid linux normal","-o",loader,
            "boot/grub/grub.cfg="+str(cfg))
        with mounted(target,root/"data","ext4") as data,mounted(esp,root/"efi","vfat") as efi:
            check_empty(data,efi)
            require(shutil.disk_usage(data).free>8*1024**3,
                    "Need at least 8 GiB free on ext4.")
            require(shutil.disk_usage(efi).free>loader.stat().st_size+4*1024**2,"Insufficient space on EFI partition.")
        print(f"Install persistent ThomOS to {target} ({uuid}); add {esp}{LOADER}.")
        print("Boot ThomOS first." if whole_disk else "Append Jarvis after existing boot order "+",".join(old))
        if not apply:
            print("Dry run complete. No destination or firmware writes.")
            return
        if not whole_disk:agree("Install on the empty partition and add a boot option?")
        require(inventory(target,esp,cmdline)==(drive,uuid),"Disk identity changed.")
        with mounted(target,root/"data","ext4",True) as data,mounted(esp,root/"efi","vfat",True) as efi:
            check_empty(data,efi)
            populate(data,root,sources,uuid)
            if whole_disk:
                (efi/"EFI/BOOT").mkdir()
                copy_checked(loader,efi/"EFI/BOOT/BOOTX64.EFI")
            directory=efi/"EFI/Jarvis"
            directory.mkdir()
            copy_checked(loader,directory/loader.name)
    require(order(run("efibootmgr"))==old,"Boot order changed before registration.")
    run("efibootmgr","--create-only","--disk",drive,"--part",number,"--label",LABEL,"--loader",LOADER)
    after=run("efibootmgr","-v")
    previous=set(re.findall(r"^Boot([0-9a-fA-F]{4})",status,re.M))
    fresh="\n".join(line for line in after.splitlines() if line[4:8] not in previous)
    boot=entry(fresh)
    reorder(old,[boot]+old if whole_disk else old+[boot])
    print("Use the firmware one-time boot menu to test Jarvis. Keep the USB for recovery.")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target",nargs="?")
    parser.add_argument("esp",nargs="?")
    mode=parser.add_mutually_exclusive_group()
    mode.add_argument("--alongside",action="store_true")
    mode.add_argument("--repair",action="store_true")
    mode.add_argument("--whole",action="store_true")
    mode.add_argument("--apply",action="store_true")
    mode.add_argument("--make-default",action="store_true")
    args=parser.parse_args()
    require(sys.platform=="linux" and platform.machine()=="x86_64" and os.geteuid()==0,
            "Requires an x86_64 Linux UEFI system and root privileges.")
    flag=Path("/sys/firmware/efi/efivars/SecureBoot-8be4df61-93ca-11d2-aa0d-00e098032b8c")
    require(flag.parent.is_mount() and (flag.read_bytes()[4:]==b"\x00" if flag.exists() else any(flag.parent.glob("BootOrder-*"))),"Requires accessible UEFI firmware variables and an unsigned-loader compatible boot.")
    cmdline=Path("/proc/cmdline").read_text().split()
    if args.alongside:
        alongside(cmdline)
    elif args.repair:
        repair(cmdline)
    elif args.whole:
        require(not args.target and not args.esp,"No partition arguments for whole disk.")
        whole(cmdline)
    elif args.make_default:
        require(not args.target and not args.esp,"No partition arguments with --make-default.")
        make_default(cmdline)
    else:
        require(args.target and args.esp,"Supply TARGET and ESP kernel device paths.")
        install(args.target,args.esp,cmdline,args.apply)


if __name__=="__main__":
    try:main()
    except (OSError,ValueError,KeyError,TypeError,subprocess.SubprocessError,EOFError) as exc:
        sys.exit("Stopped. Inspect any staged files and boot entries before retrying. "+str(exc))
