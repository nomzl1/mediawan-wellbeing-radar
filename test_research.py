import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import radar_research as r
import trend_engine as t
import utility_evidence as u

class ResearchTests(unittest.TestCase):
 def test_retrieval_citations_and_no_invention(self):
  with tempfile.TemporaryDirectory() as d,patch.object(r,'DB',Path(d)/'r.db'):
   r.rebuild([{'id':'live-sleep','title':'Sommeil podcast','axes':['content'],'sources':[{'title':'Sleep podcast public post','url':'https://example.org/exact','date':'2026-12-03'}]}])
   result=r.search('sommeil')
   self.assertEqual(result['references'][0]['url'],'https://example.org/exact')
   self.assertEqual(r.search('notarealtopicxyz')['references'],[])
   self.assertEqual(r.search('" OR * DROP TABLE evidence')['references'],[])
 def test_discovery_independent_authors_and_domain(self):
  posts=[{'author':str(i),'url':'https://example.org/'+str(i),'text':'wellness #somaticjournaling practice '+str(i)} for i in range(3)]
  self.assertTrue(any(c['query']=='somaticjournaling' for c in t.discover(posts)))
  self.assertFalse(t.discover([{**p,'author':'same'} for p in posts]))
  self.assertFalse(t.discover([{**p,'text':'wellness #cryptocoins'} for p in posts]))
 def test_cohort_marginal_gain_classification(self):
  with tempfile.TemporaryDirectory() as d,patch.object(u,'DB',Path(d)/'u.db'):
   for name,values,expected in [('fast',[0,40,50,54],'fast_decay'),('slow',[0,20,39,57],'maintained')]:
    csv='participant,repetitions,utilite_totale\n'+''.join(f'P{i:03},{q},{value}\n' for i in range(5) for q,value in enumerate(values))
    result=u.import_csv(name,csv)
    self.assertEqual(result['signal'],expected)
    self.assertEqual(result['cohort'],5)
   self.assertEqual(u.summary('absent')['signal'],'insufficient')

class RecoveryTests(unittest.TestCase):
 def test_clean_host_keeps_dated_public_case_when_provider_fails(self):
  import json
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);(root/'data').mkdir();(root/'output').mkdir()
   case={'id':'live-sleep-stories','title':'Sleep stories','axes':['content'],'lane':'short','score':50,'engine':{'updated':t.stamp()},'sources':[],'project':t.project('content','short')}
   (root/'output/engine-live.json').write_text(json.dumps({'cases':[case],'discoveries':[]}),encoding='utf-8')
   with patch.object(t,'ROOT',root),patch.object(t,'DB',root/'data/t.db'),patch.object(u,'DB',root/'data/u.db'),patch.object(r,'DB',root/'data/r.db'):
    value=t.snapshot()
    saved=next(c for c in value['cases'] if c['id']==case['id'])
    self.assertTrue(saved['embedded_case'])
    self.assertEqual(saved['engine']['updated'],case['engine']['updated'])

if __name__=='__main__':unittest.main()
