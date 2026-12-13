import asyncio, agent
from unittest.mock import patch, AsyncMock
async def test():
    p=agent.PowerRequest()
    for text in ("don't shut down", "restart the browser", "what is a reboot", "turn off the lights", "shut down tomorrow", "email Jill"):
        assert not agent.power_command(text),text
    stub=AsyncMock()
    stub.return_value.wait=AsyncMock(return_value=0)
    with patch.object(agent.Path,'exists',return_value=False),patch.object(asyncio,'create_subprocess_exec',stub):
        for phrase,confirm,method in [('shut down','confirm shutdown','PowerOff'),('restart the computer','confirm reboot','Reboot')]:
            for reply,when in [(confirm,23),('cancel',3),('confirm reboot' if method=='PowerOff' else 'confirm shutdown',4)]:
                await p.handle(phrase,1)
                await p.handle(reply,when)
                await p.handle(confirm,when+1)
                stub.assert_not_called()
            assert 'Ask now' in await p.handle(phrase,1)
            assert 'accepted' in await p.handle(confirm,5)
            assert stub.call_count==1 and stub.call_args.args[-3:]==(method,'b','false')
            stub.reset_mock()
    print("Both power actions, matching confirmation, expiry, cancellation and negative cases passed")
asyncio.run(test())
