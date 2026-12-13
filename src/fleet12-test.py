import tempfile,json,os
from pathlib import Path
import lab,forms,wifi_bridge as b
req=dict(worker='verified',activity='idle',secret='private words')
data=b.presence_data(req,12,b'abc')
assert set(data)=={'device','worker','release','activity'} and data==b.presence_data(req,12,b'abc')
assert data['device']!=b.presence_data(req,12,b'def')['device'] and len(data['device'])==24
for k in ('activity','worker'):
 try:b.presence_data(dict(req,**{k:'private data'}),12,b'abc')
 except ValueError:pass
 else:raise AssertionError
branches=[dict(label=k,ideas=v.split('/')) for k,v in [('Habitat','Coral reefs/Kelp forests'),('Creatures','Manta rays/Seahorses'),('Exploration','Sonar/Submersibles'),('Currents','Gulf Stream/Tides'),('Conservation','Plastic waste/Marine reserves'),('Depths','Twilight zone/Deep trenches')]]
args=dict(action='mind_map',topic='Ocean life',branches=branches,focus=0)
assert not forms.handle(args).startswith('Blocked')
assert forms.current['kind']=='mind_map'
assert not forms.handle(dict(action='highlight',number=2)).startswith('Blocked') and forms.current['highlight']==1
assert forms.handle(dict(args,branches=branches*2)).startswith('Blocked')
assert len(forms.current['rows'])==6
if os.getenv('THOMOS_TEST_DIR'):Path(os.environ['THOMOS_TEST_DIR'],'map.json').write_text(json.dumps(forms.current))
with tempfile.TemporaryDirectory() as td:
 lab.root=Path(td)/'lab'
 lab.site=Path(td)/'site'
 lab.draft=Path(td)/'rehearsal'
 lab.site.mkdir()
 (lab.site/'index.html').write_text('<main>Original</main>')
 assert 'thomos-tide' in lab.handle(dict(action='prepare'))
 assert not (lab.site/'thomos-tide.css').exists()
 assert (lab.draft/'index.html').read_text()=='<main>Original</main>'
 assert (lab.draft/'thomos-tide.css').read_text()==lab.THEME
 (lab.draft/'thomos-tide.css').write_text('custom')
 lab.handle(dict(action='prepare'))
 assert (lab.draft/'thomos-tide.css').read_text()=='custom'
print('Anonymous payload, native map, theme and preservation checks passed')
