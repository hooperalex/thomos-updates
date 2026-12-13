"""Run against isolated local data only, with no browser, microphone or cloud."""
import json, tempfile,time
from pathlib import Path
import events,charts,forms,media,runpy
from unittest.mock import patch

def notifications():
    for kind in events.ICONS:
        with tempfile.TemporaryDirectory() as tmp,patch.object(events,'ROOT',Path(tmp)),patch.object(events,'_next_wake',0):
            events.handle(dict(action='configure',kind=kind,mode='wake'))
            assert events.notify(kind,'Synthetic','hidden test','unique')
            assert not events.notify(kind,'Synthetic','hidden test','unique')
            row=events._tick(int(time.time()))
            assert row[1:]==(kind,'wake')
            events._route(row,'sleep')
            loud,msg=events.take()
            assert loud and 'hidden test' not in msg and not events.take()
            events._route(row,'sleep')
            assert events.take() is None
            events._route(row,'listen')
            assert events.take(active=True,can_speak=False) is None
            assert events.take(active=True)[0]
            events._route(row,'off')
            assert not events.take()
            print(kind,'OK')
def datasets():
    for i in range(2):
        result=charts.handle(dict(action="create",kind="bar",title=["Wind","Tide"][i],source="Fixture",example=True,unit=["km/h","m"][i],labels=["Morning","Evening"],series=[dict(name="Measurements",values=[i+1,i+2],x=[])]))
        assert not result.startswith("Blocked"),result
    assert len(charts.by_id)==2
    return charts.by_id
if __name__=='__main__':
    notifications()
    media.verify_variants()
    runpy.run_path(str(Path(__file__).with_name('draft-test.py')))['check']()
    print('Draft OK')
    datasets()
    print('Independent charts OK')
