"""Local tools for installing display templates and connecting MCP clients."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import widgets


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest="action",required=True)
    for action in ("check","install"):
        sub.add_parser(action).add_argument("file",type=Path)
    sub.add_parser("config",help="Print a stdio MCP client configuration")
    sub.add_parser("codex",help="Register the display in the current Codex profile")
    args=parser.parse_args()
    command=[sys.executable,"-B",str(Path(__file__).resolve().with_name("orb_mcp.py"))]
    if args.action=="config":
        print(json.dumps({"mcpServers":{"thomos":{"command":command[0],"args":command[1:]}}},indent=2))
        return
    if args.action=="codex":
        subprocess.run(["codex","mcp","add","thomos","--",*command],check=True)
        return
    try:
        spec=widgets.read_template(args.file)
        name=spec["name"]
        if name in widgets.BUILTINS:raise ValueError("Choose a name different from the built-in templates.")
        if args.action=="check":
            print("Valid template:",name)
            return
        directory=widgets.template_dir()
        directory.mkdir(parents=True,exist_ok=True)
        if len(list(directory.glob("*.json")))>=64:raise ValueError("Template directory full.")
        path=directory/(name+".json")
        with path.open("x",encoding="utf8") as f:
            json.dump(spec,f,ensure_ascii=False,indent=2)
        print("Installed",path)
    except FileExistsError:
        parser.error("Template already installed. Choose a new name or move the existing file first.")
    except (ValueError,OSError,RecursionError) as exc:
        parser.error(str(exc))


if __name__=="__main__":
    main()
