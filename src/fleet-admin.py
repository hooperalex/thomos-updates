#!/usr/bin/env python3
"""Offline operator commands. Outputs are unsigned until reviewed and countersigned."""
import argparse
import json
from pathlib import Path
import re
import release


def name(value):
    if not re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,39}",value):
        raise argparse.ArgumentTypeError("Invalid device ID")
    return value


def load(path):
    with path.open("rb") as stream:
        raw=stream.read(release.MAX_BYTES+1)
    if len(raw)>release.MAX_BYTES:raise ValueError("Package too large")
    return json.loads(raw)


def manifest(body):
    return {key:body[key] for key in ("version","files")}


def promote(body,envelope,public,pilot,targets):
    if body.get("stage")!="pilot" or body["targets"]!=[pilot] or not targets or pilot in targets:
        raise ValueError("Incorrect pilot or stable targets")
    release.check_pilot(body,envelope,public,pilot)
    return dict(manifest(body),stage="stable",targets=targets,proof=envelope,
                pilot=pilot,pilot_key=public.read_text())


def inventory(keys,receipts):
    # Registered devices with no report must remain visible to the operator.
    for key in sorted(keys.glob("*.pub")):
        device=name(key.stem)
        path=receipts/(device+".json")
        if not path.exists():
            yield dict(device=device,state="no report")
            continue
        receipt=release.check_receipt(load(path),key)
        if receipt["device"]!=device:raise ValueError("Device identity mismatch")
        yield receipt


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    commands=cli.add_subparsers(dest="command",required=True)
    pilot=commands.add_parser("pilot")
    pilot.add_argument("bundle",type=Path)
    pilot.add_argument("device",type=name)
    pilot.add_argument("output",type=Path)
    stable=commands.add_parser("promote")
    stable.add_argument("bundle",type=Path)
    stable.add_argument("device",type=name)
    stable.add_argument("public",type=Path)
    stable.add_argument("receipt",type=Path)
    stable.add_argument("output",type=Path)
    stable.add_argument("targets",type=name,nargs="+")
    report=commands.add_parser("inventory")
    report.add_argument("keys",type=Path)
    report.add_argument("receipts",type=Path)
    args=cli.parse_args()
    if args.command=="inventory":
        print(json.dumps(list(inventory(args.keys,args.receipts)),indent=2))
        return
    body=load(args.bundle)
    if args.command=="pilot":
        result=dict(manifest(body),stage="pilot",targets=[args.device])
    else:
        result=promote(body,load(args.receipt),args.public,args.device,args.targets)
    raw=release.canonical(result)
    if len(raw)>release.MAX_BYTES:raise ValueError("Release exceeds the signed package limit")
    with args.output.open("xb") as out:out.write(raw)


if __name__=="__main__":main()
