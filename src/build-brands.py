"""Pass the extracted simple-icons 16.40.0 package as the first argument."""
from pathlib import Path
import json,re,gzip,sys,xml.etree.ElementTree as ET
root=Path(sys.argv[1])
rows=[]
for row in json.loads((root/'data/simple-icons.json').read_text()):
 slug=row['slug']
 if not re.fullmatch('[a-z0-9-]+',slug):continue
 svg=ET.parse(root/'icons'/(slug+'.svg')).getroot()
 d=svg.find('{http://www.w3.org/2000/svg}path').get('d')
 if not re.fullmatch(r'[-+0-9Ee.,MmZzLlHhVvCcSsQqTtAa \t\r\n]+',d) or not re.fullmatch('[A-Fa-f0-9]{6}',row['hex']):continue
 rows.append([slug,row['title'],row['hex'],d])
with gzip.open('brands.gz','wt') as f:json.dump(rows,f,ensure_ascii=False)
print(len(rows))
