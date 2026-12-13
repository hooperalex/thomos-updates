"""Use two isolated Pulse streams in the disposable Debian test guest."""
import asyncio,health,subprocess,json
async def main():
    assert (await health.command('pactl','get-default-sink')).strip()=='auto_null'
    streams=[]
    def volumes():
        rows=json.loads(subprocess.check_output(['pactl','--format=json','list','sink-inputs']))
        return {s['properties']['application.name']:(str(s['index']),tuple(v['value'] for v in s['volume'].values())) for s in rows if s['properties']['application.name'] in ('Chromium','Jill')}
    try:
        for app in ['Chromium','Jill']:
            streams.append(subprocess.Popen(['pacat','--raw','--client-name='+app],stdin=subprocess.PIPE))
        await asyncio.sleep(.3)
        idx=volumes()['Chromium'][0]
        await health.command('pactl','set-sink-input-volume',idx,'52000','39000')
        old=volumes()
        d=health.BrowserDucking()
        task=asyncio.create_task(d.run())
        d.speech()
        await asyncio.sleep(.25)
        low=volumes()
        print(old,low)
        assert low['Jill']==old['Jill'] and low['Chromium'][1]==(28600,21450)
        d.speech()
        await asyncio.sleep(.56)
        assert volumes()==low
        await asyncio.sleep(.38)
        assert volumes()==old
        d.speech()
        await asyncio.sleep(.25)
        assert volumes()==low
        await d.finish(task)
        assert volumes()==old
        await d.apply(True)
        await health.command('pactl','set-sink-input-volume',idx,'12345')
        await d.apply(False)
        assert volumes()['Chromium'][1]==(12345,12345)
        print("Ducking, resume, hangup and manual override passed")
    finally:
        for child in streams:child.terminate();child.wait()
asyncio.run(main())
