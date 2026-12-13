"""Offline voice command regression. Never connect a mailbox."""
import forms,time,json
def say(text):
    start=time.monotonic()
    command=forms.command(text)
    assert command and not forms.handle(command).startswith("Blocked:"),text
    assert time.monotonic()-start<1
    return forms.current.copy()
def check():
    views=[say("Can you draft an email for me using a micro-widget?")]
    for phrase in ("Um, let's say to Sam Lee","Change the subject to Tomorrow","Body should say Meet at noon.","CC pat@example.org","Change the recipient to Lee"):
        views.append(say(phrase))
    assert views[-1]['draft']==dict(To='Lee',Subject='Tomorrow',Body='Meet at noon.',Cc='pat@example.org')
    stale=forms.command('Subject: stale')
    before=say('Subject: changed')
    assert forms.handle(stale).startswith("Blocked:") and forms.current==before
    assert not forms.command('send it') and not forms.command('why didn’t you update it')
    assert not say('Draft a new email')['draft']
    forms.clear()
    assert not forms.command("to Sam")
    assert not forms.command("don't write an email")
    return views
if __name__=='__main__':print(json.dumps(check()))
