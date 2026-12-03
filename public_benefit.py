"""Reproducible public benefit proxies, not cardinal economic utility or market forecasts."""
import collections,hashlib,json,random,statistics,zipfile,xml.etree.ElementTree as ET
from pathlib import Path
ROOT=Path(__file__).resolve().parent
DATA=ROOT/'data/public-benefit'
OUT=ROOT/'output/public-benefit.json'
NS={'x':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}

def read_rows(path):
 with zipfile.ZipFile(path) as z:
  strings=[''.join(t.itertext()) for t in ET.fromstring(z.read('xl/sharedStrings.xml')).findall('x:si',NS)]
  for row in ET.fromstring(z.read('xl/worksheets/sheet1.xml')).findall('x:sheetData/x:row',NS)[1:]:
   d={}
   for c in row.findall('x:c',NS):
    v=c.find('x:v',NS)
    if v is not None:d[''.join(filter(str.isalpha,c.attrib['r']))]=strings[int(v.text)] if c.attrib.get('t')=='s' else v.text
   yield d

def summarize(rows,minimum_minutes=4):
 groups={};eligible=0
 for row in rows:
  try:day=int(float(row['B']));pre=float(row['D']);post=float(row['F']);minutes=float(row['J'])
  except (ValueError,KeyError):continue
  if not 1<=day<=28 or minutes<minimum_minutes:continue
  eligible+=1
  groups.setdefault(row['C'],{}).setdefault(row['A'],{}).setdefault((day-1)//7,[]).append(post-pre)
 result={}
 rng=random.Random(30122026)
 for group,people in groups.items():
  vectors=[[statistics.mean(p[w]) for w in range(4)] for p in people.values() if all(len(p.get(w,[]))>=2 for w in range(4))]
  if len(vectors)<5:continue
  means=[statistics.mean(v[w] for v in vectors) for w in range(4)]
  differences=[v[3]-v[0] for v in vectors]
  bs=sorted(statistics.mean(rng.choices(differences,k=len(differences))) for _ in range(2000))
  low,high=bs[49],bs[1949]
  result[group]={'participants':len(vectors),'weeks':[{'label':'S'+str(i+1),'value':v} for i,v in enumerate(means)],'initial':means[0],'final':means[3],'change':means[3]-means[0],'change_ci95':[low,high], 'retention':means[3]/means[0] if means[0]>=.5 else None,'unit':'Points PANAS positifs gagnés après une séance','observed_days':28,'sessions':sum(len(v) for p in people.values() if all(len(p.get(w,[]))>=2 for w in range(4)) for v in p.values())}
 return result

def build():
 path=next(DATA.glob('*.xlsx'));rows=list(read_rows(path))
 value={'source':'https://zenodo.org/records/7531489','data_doi':'10.5061/dryad.mpg4f4r0v','paper':'https://pmc.ncbi.nlm.nih.gov/articles/PMC9873947/','license':'CC0-1.0','sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'groups':summarize(rows),'sensitivity_all_timers':summarize(rows,0),'method':'Post PANAS − pré PANAS pour chaque séance ; moyenne individuelle par semaine puis moyenne sur les mêmes personnes dans les quatre semaines. Min. deux séances de ≥4 minutes par semaine. IC95 exploratoire : bootstrap apparié de 2000 tirages par participant.','limit':'Indicateur approché de bénéfice ressenti, pas une utilité économique mesurée ni une prédiction de durée. Panel sélectionné sur la complétude, observance déclarative/timer et étude de 2023 : pas un échantillon du public Mediawan. Aucun résultat au-delà de 28 jours.'}
 OUT.write_text(json.dumps(value,ensure_ascii=False,indent=2),encoding='utf-8')
 print(json.dumps({k:{'n':v['participants'],'first':round(v['initial'],2),'last':round(v['final'],2),'CI':v['change_ci95']} for k,v in value['groups'].items()}))

if __name__=='__main__':
 import sys
 if '--download' in sys.argv:
  from urllib.request import urlopen
  DATA.mkdir(parents=True,exist_ok=True)
  metadata=json.load(urlopen('https://zenodo.org/api/records/7531489',timeout=30))
  if metadata.get('metadata',{}).get('license',{}).get('id')!='cc-zero':raise ValueError('Licence à revérifier')
  for f in metadata['files']:
   if f['key'].endswith('.xlsx'):
    raw=urlopen(f['links']['self'],timeout=30).read(2000000)
    (DATA/Path(f['key']).name).write_bytes(raw)
 build()
