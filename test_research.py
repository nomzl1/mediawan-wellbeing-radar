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

class HistoryTests(unittest.TestCase):
 def test_partial_months_not_drawn_as_collapses(self):
  import datetime as dt
  rows=[{'day':'2025-01-31','value':1}]+[{'day':str(dt.date(2025,2,1)+dt.timedelta(days=i)),'value':1} for i in range(28)]+[{'day':'2025-03-01','value':1}]
  c=t.case_from(next(v for v in t.CATALOG if v[0]=='creatine'),{'wikimedia':{'rows':rows,'url':'https://example.org','collected':t.stamp()}})
  self.assertEqual(c['histories']['long']['series'],[{'label':'2025-02','value':28}])
 def test_general_sleep_page_is_context_not_specific_trend(self):
  import datetime as dt
  rows=[{'day':str(dt.date(2024,1,1)+dt.timedelta(days=i)),'value':1 if i<365 else 2} for i in range(730)]
  c=t.case_from(next(v for v in t.CATALOG if v[0]=='sleep-stories'),{'wikimedia':{'rows':rows,'url':'https://example.org','collected':t.stamp()}})
  self.assertFalse(c['engine']['long']['eligible'])
  self.assertIn('générale',c['engine']['long']['reason'])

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

class PublicBenefitTests(unittest.TestCase):
 def test_same_cohort_and_within_session_difference(self):
  import public_benefit as b
  rows=[]
  for person in range(5):
   for week in range(4):
    for offset in range(2):rows.append({'A':str(person),'B':str(week*7+offset+1),'C':'test','D':'10','F':str(11+week),'J':'5'})
  rows.append({'A':'incomplete','B':'1','C':'test','D':'0','F':'999','J':'5'})
  value=b.summarize(rows)['test']
  self.assertEqual(value['participants'],5)
  self.assertEqual([v['value'] for v in value['weeks']],[1,2,3,4])
  self.assertEqual(value['change_ci95'],[3,3])
 def test_forum_proxy_never_fabricates_numeric_satisfaction(self):
  import benefit_evidence as b
  case={'id':'live-magnesium','sources':[]}
  b.attach([case]);u=case['utility_evidence']
  self.assertEqual(u['kind'],'qualitative')
  self.assertEqual(u['series'],[])
  self.assertNotIn('initial',u)
  self.assertTrue(any(r['trajectory']=='maintained' for r in case['forums']))

class ChillsTests(unittest.TestCase):
 def test_actual_counterbalanced_order_used(self):
  import chills_benefit as b
  codes=['A07','A4','A6','A16','A17','AD'];rows=[]
  for i in range(6):
   order=codes[i:]+codes[:i];r={'FL_24_DO':'|'.join(order)}
   r.update({code+' video like':str(10-q) for q,code in enumerate(order)})
   rows.append(r)
  v=b.analyze(rows)
  self.assertEqual([x['value'] for x in v['series']],[10,9,8,7,6,5])
  self.assertEqual(v['drop'],.5)
  self.assertGreater(v['fit']['k'],0)

if __name__=='__main__':unittest.main()
