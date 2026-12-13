"""Isolated history, real lossless audio, optional shipped encoder and queue recovery."""
import os,sys,json,subprocess,tempfile
from pathlib import Path
import journal as j
with tempfile.TemporaryDirectory() as d:
    os.environ['HOME']=d
    sid=j.begin()
    assert j.recording()
    audio=j.CallAudio()
    for i in range(50):
        for name,value in [('mic',12),('assistant',32)]:audio.push(name,bytes([value,0])*480)
    audio.close()
    assert not audio.failed
    for name,value in [('mic',12),('assistant',32)]:
        pcm=subprocess.check_output(['ffmpeg','-loglevel','error','-i',audio.folder/(name+'.flac'),'-f','s16le','-'])
        assert pcm==bytes([value,0])*24000
    for i in range(15):
        j.fragment('user' if i%2==0 else 'assistant','We planned a holiday in Paris' if i==7 else 'Talking about trains '+str(i),i,i+1)
        j.record('page','Paris travel')
    work=j.start_task('build a schedule')
    assert j.queue_work(work,'Draft a schedule')
    j.end()
    j._db.close();j._db=None
    j.begin()
    assert j.claim_work()==(work,'Draft a schedule')
    assert not j.claim_work()
    j.end_work(work,'completed','Schedule ready')
    assert 'Schedule ready' in j.work_status()
    assert len(json.loads(j.recent_calls())[0]['exchange'])==8
    hits=json.loads(j.handle(dict(action='prior',query='holiday')))
    assert len(hits)==1
    for side in ('before','after'):
        assert sum(x['kind'] in j._SPEECH for x in hits[0][side])==5
        assert any(x['kind']=='page' for x in hits[0][side])
    assert 'holiday' in j.recall('holiday')
    if len(sys.argv)>1:
        j._model_dir=Path(sys.argv[1])
        with j._transaction() as db:db.execute('UPDATE embedding_queue SET ready=0')
        while j._index_batch():pass
        results=json.loads(j.handle(dict(action='similar',query='vacation in France',session='prior')))
        assert 'holiday' in results[0]['detail'],results[0]['detail']
        assert 'possible semantic' in j.recall('vacation in France')
    print(j.history_status())
    j.set_recording(False)
    j.fragment('user','not recorded',0,1)
    j._db.close();j._db=None
    assert not j.recording()
    assert not json.loads(j.handle(dict(action='search',query='not recorded')))
    j.set_recording(True)
    assert j.recording()
    print('Exact audio, SQLite restart, transcript, context, retrieval, queue and opt-out passed')
