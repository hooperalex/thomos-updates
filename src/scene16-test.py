"""Deterministic scene changes, optional real NanoDet smoke test and idle handoff."""
from pathlib import Path
import json,tempfile,os,sys
with tempfile.TemporaryDirectory() as tmp:
    os.environ["HOME"]=tmp
    import faces as f,journal as j
    assert len(f._LABELS)==80
    w=f.SceneWatch()
    w.observe_objects(("bottle",),0,True)
    w.observe_objects((),2,True)
    assert not w.take(2)
    w.observe_objects(("dog",),4,True)
    w.observe_objects(("dog",),6,True)
    assert json.loads(w.take(6))["possible_new_objects"]==["dog"]
    assert not w.take(7)
    for t in range(12,66,6):
        w.observe_objects(("dog",) if t!=18 else (),t,True)
        assert not w.take(t)
    for t in (66,72,78):w.observe_objects((),t,True)
    assert not w.current(78)
    for t in (80,82):w.observe_objects(("dog",),t,True)
    assert not w.take(82)
    w.observe_people('{"presence":"absent"}',85)
    assert not w.take(85)
    for i in range(2):w.observe_people('{"presence":"recognized","name":"Test"}',90+i)
    assert json.loads(w.take(92))["people"]["name"]=="Test"
    for i in range(5):w.observe_people('{"presence":"absent"}',94+i)
    assert not w.take(98)
    for i in range(99,108):w.observe_people('{"presence":"absent"}',i)
    assert not w.take(108)
    for i in range(148,153):w.observe_people('{"presence":"absent"}',i)
    assert not w.take(152)
    for i in range(153,155):w.observe_people('{"presence":"unknown"}',i)
    assert json.loads(w.take(155))["people"]["presence"]=="unknown"
    assert not w.current(120)
    assert f.object_control("off") and not f.objects_enabled()
    assert f.object_control("on") and f.objects_enabled()
    j.begin()
    task=j.start_task("build a timer")
    j.end()
    assert not j.prepare_followup()
    with j._transaction() as db:db.execute("UPDATE tasks SET started=started-40")
    assert j.prepare_followup() and not j.prepare_followup()
    assert task in j.followup()
    assert not j.claim_work()
    j.finish(task,"completed")
    assert not j.followup()
    print("Scene stability, cooldowns, expiry and one-time handoff passed")
    if len(sys.argv)>1:
        import cv2,numpy as np
        f.load_objects()
        labels=f.detect_objects(Path(sys.argv[1]).read_bytes())
        print('NanoDet',labels)
        assert 'dog' in labels and 'bicycle' in labels
        assert not f.detect_objects(cv2.imencode('.jpg',np.zeros((480,640,3),np.uint8))[1].tobytes())
