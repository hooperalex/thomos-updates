"""Offline sanity checks for registered tools, voice routing, privacy and display choices."""
import ast,os,re,time
from pathlib import Path
import widgets,wifi_bridge
code=ast.parse(Path('agent.py').read_text())
names={'WORKER_STATES','worker_last','examples','worker_question','worker_fault','worker_summary','tool_brief','available_tools'}
nodes=[n for n in code.body if getattr(n,'name','') in names or isinstance(n,ast.Assign) and getattr(n.targets[0],'id','') in names]
exec(compile(ast.Module(body=nodes,type_ignores=[]),'agent.py','exec'))
backend_tools=[dict(name=name,description='') for name in examples]
assert len(backend_tools)==27
for phrase in ('do you have codex','check code x','can you check if codex is working','is codex available','codex status'):
    assert worker_question(phrase)
for phrase in ('use codex to make an app','can you use codex to write a game','what is a codex'):
    assert not worker_question(phrase)
assert 'Codex' in tool_brief() and 'Chart' in tool_brief()
assert worker_fault('codex_byok_restricted_by_api_credit_promo')=='benefit'
for state in WORKER_STATES:
    assert wifi_bridge.worker_data(dict(source='task',state=state,text='private'),11)==dict(source='task',state=state,release=11)
for query in ('charts','task','email','weather','app preview','comparison','slides','contact','note'):
    assert widgets.templates(query),query
print('Worker status, routing, templates and reporting checks passed')
