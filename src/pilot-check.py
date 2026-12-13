"""Build a clean pilot bundle or check a dedicated Debian kiosk without cloud audio."""
import hashlib
import http.client
import json
import math
import os
from pathlib import Path
import platform
import re
import shutil
import socket
import ssl
import subprocess
import sys
import tarfile
import time

BASE=Path(__file__).resolve().parent


def manifest():
    files=set("""pilot-install pilot-check.py pilot-settings.py pilot-guide.md install.sh packages.sh
        wake-install.sh face-install.sh dictation-install.sh embedding-install.sh focus.py 90-voice-vm.conf
        Vault.md Swarm.md Events-and-updates.md README.md assets/LICENSES.txt assets/NotoColorEmoji.ttf assets/chart.js assets/icons.sqlite
        assets/topics.json backdrops/index.json""".split())
    # Include explicit runtime files installed by the shared installer. Never walk $HOME.
    for line in (BASE/"install.sh").read_text().splitlines():
        if line.startswith(("install -m644 ","install -m755 ")):
            files.update(name for name in line.split()[2:-1] if "*" not in name)
    files.update("backdrops/"+item["file"] for item in json.loads((BASE/"backdrops/index.json").read_text()))
    for name in files:
        path=BASE/name
        if not re.fullmatch(r"(?:assets/|backdrops/)?[a-zA-Z0-9][a-zA-Z0-9_.@-]*",name) or path.resolve()!=path or not path.is_file():
            raise SystemExit(f"Invalid or missing package asset: {name}")
        if name.endswith(".py"):
            compile(path.read_bytes(),name,"exec")
    return sorted(files)


def package(target):
    files=manifest()
    with tarfile.open(target,"x:gz") as archive:
        for name in files:
            path=BASE/name
            info=tarfile.TarInfo("voice-pilot/"+name)
            info.size=path.stat().st_size
            info.mode=0o755 if os.access(path,os.X_OK) else 0o644
            with path.open("rb") as infile:
                archive.addfile(info,infile)
    print(f"Packaged {len(files)} application files. SHA-256 {hashlib.sha256(Path(target).read_bytes()).hexdigest()}")


def preflight():
    print(f"Source check passed for {len(manifest())} files.")
    if platform.system()!="Linux" or not Path("/run/systemd/system").exists():
        raise SystemExit("Install on a systemd Debian 13 target.")
    distro=platform.freedesktop_os_release()
    if distro.get("ID")!="debian" or distro.get("VERSION_ID")!="13":
        raise SystemExit("Pilot target is Debian 13.")
    arch=platform.machine()
    if arch not in ("x86_64","aarch64"):
        raise SystemExit("Requires amd64 or arm64.")
    if arch=="x86_64" and "avx2" not in Path("/proc/cpuinfo").read_text().split():
        raise SystemExit("The packaged x86 embedding model targets AVX2.")
    ram=int(Path("/proc/meminfo").read_text().split()[1])/1048576
    free=shutil.disk_usage("/opt").free/2**30
    print(f"{arch}, {os.cpu_count()} CPUs, {ram:.1f} GiB usable RAM, {free:.1f} GiB free on /opt.")
    if ram<4.5 or (os.cpu_count() or 0)<4 or free<8:
        print("Below pilot sizing target. Check available resources before installing.")
    if not Path("/etc/ssl/certs/ca-certificates.crt").is_file():
        raise SystemExit("Install ca-certificates first.")
    network()
    print("Preflight passed. Network TLS verified. Run the device checks after installation.")


def network():
    with socket.create_connection(("api.openai.com",443),timeout=5) as conn:
        with ssl.create_default_context().wrap_socket(conn,server_hostname="api.openai.com"):
            pass


def local(port,route):
    conn=http.client.HTTPConnection("127.0.0.1",port,timeout=2)
    try:
        conn.request("GET",route)
        response=conn.getresponse()
        if response.status!=200:
            raise RuntimeError("Service unavailable")
        return response.read(256000)
    finally:
        conn.close()


def display():
    if local(8090,"/status").strip() not in (b"off",b"sleep",b"talk",b"listen",b"wait"):
        raise RuntimeError("Voice agent not ready")
    pages=json.loads(local(9222,"/json/list"))
    if not any(p.get("type")=="page" and p.get("url","").startswith("http://127.0.0.1:8090/") for p in pages):
        raise RuntimeError("Kiosk page not running")
    connectors=list(Path("/sys/class/drm").glob("card*-*/status"))
    if connectors and not any(p.read_text().strip()=="connected" for p in connectors):
        raise RuntimeError("No connected display")


def audio(kind):
    def pulse(*args):
        return subprocess.check_output(["pactl",*args],stderr=subprocess.DEVNULL,timeout=4).decode().strip()
    device=pulse("get-default-"+kind)
    if not device or device.endswith(".monitor") or device.startswith("auto_null"):
        raise RuntimeError("Missing hardware audio route")
    if pulse("get-"+kind+"-mute",device)!="Mute: no":
        raise RuntimeError("Muted audio route")
    if not any(int(n) for n in re.findall(r"(\d+)%",pulse("get-"+kind+"-volume",device))):
        raise RuntimeError("Volume is zero")


def wake_model():
    import wake
    model=wake.load()
    if not math.isfinite(wake.score(model,bytes(2560))):
        raise RuntimeError("Invalid wake inference")
    return model


def exercise():
    if (Path(os.environ["XDG_RUNTIME_DIR"])/"voice-key").exists() or local(8090,"/status").strip()!=b"off":
        raise SystemExit("Mute first and wait until the voice agent is off.")
    import companion, wake
    model=wake_model()
    args=["--raw","--format=s16le","--channels=1"]
    subprocess.run(["pacat",*args,"--rate=24000"],input=companion.chime_pcm(),timeout=5,check=True)
    if input("Did you hear two notes? [y/N] ").strip().lower() not in ("yes","y"):
        raise SystemExit("Speaker check failed.")
    print("Say Hey Jarvis now. Local microphone test for up to 8 seconds.",flush=True)
    with subprocess.Popen(["timeout","9s","parec",*args,"--rate=16000","--latency-msec=40"],stdout=subprocess.PIPE) as mic:
        try:
            for _ in range(100):
                chunk=mic.stdout.read(2560)
                if len(chunk)!=2560:break
                if wake.score(model,chunk)>=.6:
                    print("PASS  Speaker, microphone and live wake detection.")
                    return
        finally:
            mic.terminate()
    raise SystemExit("Wake phrase not detected. Check microphone selection and retry.")


def check(mode):
    if mode=="startup":
        for _ in range(45):
            try:
                display()
                audio("source")
                audio("sink")
                break
            except Exception:
                time.sleep(1)
    failed=[]
    for label,probe in (("Display and kiosk",display),("Microphone route",lambda:audio("source")),
                        ("Speaker route",lambda:audio("sink")),("Wake model",wake_model),("Network TLS",network)):
        try:
            probe()
            print("PASS ",label,flush=True)
        except Exception as exc:
            failed.append(label)
            print("FAIL ",label,"-",str(exc) if type(exc) is RuntimeError else type(exc).__name__,flush=True)
    if failed:
        raise SystemExit("Check the failed components and rerun voice-pilot check.")
    if mode=="exercise":
        exercise()


if __name__=="__main__":
    mode=sys.argv[1]
    if mode=="package":package(sys.argv[2])
    elif mode=="dry-run":preflight()
    elif mode in ("startup","check","exercise"):check(mode)
    else:raise SystemExit("Invalid pilot command")
