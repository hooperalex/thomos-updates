"""Run from the installed voice directory with env/bin/python -B - <voice-pace-test.py."""
import asyncio, os, tempfile
from unittest.mock import patch
import agent, wake
with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ,HOME=tmp):
    wake.preferred_name.cache_clear()
    for command, target, voice in [
        ("Can we change you to Jill rather than Jack?", "Jill", "marin"),
        ("Switch back to Jack.", "Jack", "cedar"),
        ("Can I change it to Jill from Jack?", "Jill", "marin"),
        ("Change from Jill to Jack", "Jack", "cedar"),
        ("Hey Jack, switch to Jill please", "Jill", "marin")]:
        assert agent.shortcut(command)=="persona",command
        assert agent.persona_choice(command)==target,command
        asyncio.run(agent.choose_persona(target))
        wake.preferred_name.cache_clear()
        assert wake.preferred_name()==target and agent.preferred_voice()==voice
        assert wake.phrase(target)=="Hey "+target
    for text in ("email Jill","change the subject to Jack","tell me about Jill","switch to the browser","use the Marin voice"):
        assert not agent.persona_choice(text),text
    print("Voice switches and unrelated commands passed")
wake.preferred_name.cache_clear()
for text,tool in [("tell me about dolphins","show_visual"),("how do birds fly","present_slides"),("what is a volcano","show_visual"),("suggest some activities","show_markdown")]:
    assert tool in agent.display_intent(text),text
assert not agent.display_intent("voice only tell me about dolphins")
print("Display routing passed", len(agent.voice_prompt), len(agent.live_config()["instructions"]))
