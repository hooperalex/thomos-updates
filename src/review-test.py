import tempfile,unittest,os,json
from pathlib import Path
from unittest.mock import patch
import journal as j,reflection as r,wifi_bridge as w,slides
class Review(unittest.TestCase):
    def test_journal(self):
        with tempfile.TemporaryDirectory() as folder,patch.dict(os.environ,HOME=folder):
            for i in range(3):
                sid=j.begin()
                (j._folder()/'transcripts').touch()
                j.record('user','My password is hidden' if i==0 else 'Show options')
                j.record('performance',json.dumps(dict(requested_views=[])))
                j.end()
                session,data=j.pending_review()
                self.assertEqual(session,sid)
                self.assertNotIn('hidden',str(data))
                if i:self.assertIn('Show options',str(data))
                self.assertIsNone(j.pending_review())
                j.complete_review(sid,dict(summary='local private material',visual='missing',issue='none',lesson='show_first'))
                if i<2:self.assertIsNone(j.feedback_batch())
            self.assertIn("visuals",j.lessons())
            ids,batch=j.feedback_batch()
            self.assertEqual(len(ids),3)
            self.assertEqual(w.review_data(dict(batch,summary='private'),batch['version']),dict(release=batch['version'],counts=dict(display=3)))
            self.assertIsNone(j.feedback_batch())
            for counts in ({'display':True},{'private':1},{'none':41}):
                with self.assertRaises(ValueError):w.review_data(dict(batch,counts=counts),10)
    def test_card(self):
        c=slides.LiveCard()
        for q in ['what is 13 times two','compare A and B','how do I make bread','give me some ideas','tell me the news']:
            c.begin(q)
            c.spoken('Try this. Then ')
            c.spoken('do that.')
            self.assertEqual(c.current()['rows'],[['Try this.'],['Then do that.']])
            c.spoken(' My password is')
            self.assertIsNone(c.current())
        for q in ('just tell me the weather','no visuals please','my private email','stop'):
            c.begin(q)
            c.spoken('Never show')
            self.assertIsNone(c.current())
if __name__=='__main__':unittest.main()
