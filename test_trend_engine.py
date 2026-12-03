import datetime as dt
import tempfile
from pathlib import Path
import unittest
from unittest.mock import patch
import trend_engine as t
import utility_evidence as u

def windows(counts,capped=False):
    result=[]
    for (start,end),n in zip(t.weeks(dt.date(2026,12,3)),counts):
        posts=[{'author':f'author-{i%12}','day':str(start+dt.timedelta(days=i%7))} for i in range(n)]
        result.append({'start':str(start),'end':str(end),'posts':posts,'count':n,'capped':capped})
    return result

class EngineTests(unittest.TestCase):
    def test_rise_needs_diffusion(self):
        self.assertTrue(t.analyze_windows(windows([8,10,10,25]))['eligible'])
        value=windows([8,10,10,25])
        for p in value[-1]['posts']:p['author']='one-author'
        self.assertFalse(t.analyze_windows(value)['eligible'])
    def test_capped_or_zero_baseline_never_ranks(self):
        self.assertIsNone(t.analyze_windows(windows([100]*4,True))['score'])
        self.assertIsNone(t.analyze_windows(windows([0,0,0,20]))['score'])
    def test_incomplete_windows_not_filled_zero(self):
        self.assertFalse(t.analyze_windows(windows([10,20,30]))['eligible'])
    def test_decline_not_short(self):
        self.assertFalse(t.analyze_windows(windows([30,30,30,10]))['eligible'])
    def test_normalization_bounded(self):
        a=t.analyze_windows(windows([3,3,3,99]))
        self.assertTrue(0<=a['score']<=100)
        self.assertTrue(all(0<=v<=1 for v in a['vector']))
    def test_short_past_not_long_prediction(self):
        self.assertFalse(t.long_evidence({'rows':[{'day':'2026-01-01','value':99999}]*20})['eligible'])
        self.assertIn('2–3',t.project('content','long')['duration'])
        self.assertIn('Aucun feu vert',t.project('content','long')['condition'])
    def test_utility_requires_same_person_consecutive_q(self):
        with tempfile.TemporaryDirectory(dir=t.ROOT/'data') as folder,patch.object(u,'DB',Path(folder)/'utility.sqlite3'):
            value=u.import_csv('live-asmr','participant,repetitions,utilite_totale\nP001,0,0\nP001,1,25\nP002,2,70\n')
            self.assertEqual(value['paired_reports'],1)
            self.assertEqual(value['series'][0]['gain'],25)
            self.assertEqual(value['participants'],2)
    def test_utility_rejects_names_and_nan(self):
        with self.assertRaises(ValueError):u.import_csv('x','participant,repetitions,utilite_totale\nAlice,1,50\n')
        with self.assertRaises(ValueError):u.import_csv('x','participant,repetitions,utilite_totale\nP001,1,nan\n')
    def test_key_validation_no_echo(self):
        with self.assertRaises(ValueError) as err:t.configure_youtube('SECRET')
        self.assertNotIn('SECRET',str(err.exception))

if __name__=='__main__':unittest.main()
