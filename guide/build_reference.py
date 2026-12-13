"""Generate the Markdown reference from a reviewed UnderstandAnything snapshot."""
import json
from pathlib import Path
from collections import defaultdict

root=Path(__file__).resolve().parents[1]
graph=json.loads((root/'docs/knowledge-graph.json').read_text())
nodes={n['id']:n for n in graph['nodes']}
assert len(nodes)==len(graph['nodes'])
base="https://github.com/hooperalex/thomos-updates/blob/"+graph['project']['gitCommitHash']+"/"
tests=defaultdict(set)
for e in graph['edges']:
    a,b=nodes[e['source']],nodes[e['target']]
    if e['type']=='tested_by':tests[a['filePath']].add(b['filePath'])
def link(path):
    return f'[{path}]({base}{path})'
lines=['# Source file reference','','[Search symbols and dependencies](https://hooperalex.github.io/thomos-updates/code.html) · [Architecture](README.md)','',
       'This generated index links to the analysed revision. Test links indicate related code. They do not certify coverage.','']
seen=set()
for layer in graph['layers']:
    lines+=['## '+layer['name'],'',layer['description'],'']
    for id in sorted(layer['nodeIds']):
        n=nodes[id]
        path=n['filePath']
        assert (root/path).is_file() and path not in seen,path
        seen.add(path)
        lines+=['### '+link(path),'',n['summary'],'']
        if tests[path]:
            lines+=['Related tests — '+', '.join(map(link,sorted(tests[path]))),'']
assert seen=={n['filePath'] for n in graph['nodes']}
(root/'guide/FILES.md').write_text('\n'.join(lines).strip()+'\n')
print(len(seen),'files indexed')
