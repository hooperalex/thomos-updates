"""Check local guide links, graph targets and release filename consistency offline."""
import json
from pathlib import Path
import re
from urllib.parse import unquote

root=Path(__file__).resolve().parents[1]
graph=json.loads((root/'docs/knowledge-graph.json').read_text())
ids={n["id"] for n in graph["nodes"]}
assert len(ids)==len(graph["nodes"])
for edge in graph["edges"]:
    assert {edge["source"],edge["target"]}<=ids
for block in graph["tour"]+graph["layers"]:
    assert set(block["nodeIds"])<=ids
for n in graph["nodes"]:
    path=root/n['filePath']
    assert path.is_file(),path
    if "lineRange" in n:
        start,end=n["lineRange"]
        assert 1<=start<=end<=len(path.read_bytes().splitlines()),n["id"]
guides=[*root.glob("*.md"),*(root/'guide').glob("*.md")]
for p in guides:
    for target in re.findall(r'\]\(([^)]+)\)',p.read_text()):
        target=unquote(target.split('#')[0])
        if not target or '://' in target:continue
        assert (p.parent/target).exists(),(p,target)
tag=re.search(r'/releases/download/(v[0-9]+)/ThomOS-',(root/'USB-START.md').read_text())[1]
for p in ['README.md','USB-START.md','docs/index.html']:
    assert f'/releases/download/{tag}/ThomOS-{tag}-x86_64-UEFI.img' in (root/p).read_text(),p
print(len(guides),"guides and",len(ids),"graph nodes checked")
