"""Independent descriptive reanalysis of the public Figshare archive, not replication of N=58 paper."""
import csv,hashlib,json,math,statistics
from pathlib import Path
ROOT=Path(__file__).resolve().parent

def analyze(rows):
 values=[]
 for r in rows:
  order=r.get('FL_24_DO','').split('|')
  if len(order)!=6 or set(order)!={'A07','A4','A6','A16','A17','AD'}:continue
  try:
   ratings=[float(r[k+' video like']) for k in order]
   if not all(math.isfinite(v) and 0<=v<=10 for v in ratings):continue
  except (ValueError,KeyError):continue
  values.append(ratings)
 means=[statistics.mean(v[q] for v in values) for q in range(6)]
 # Log-linear exponential fit to group means. Repetition rank is not calendar time.
 logs=[math.log(v) for v in means];slope=sum((q-2.5)*(v-statistics.mean(logs)) for q,v in enumerate(logs))/17.5
 k=max(0,-slope);a=math.exp(statistics.mean(logs)+k*2.5)
 return {'participants':len(values),'series':[{'label':'Vidéo '+str(i+1),'value':v} for i,v in enumerate(means)],'initial':means[0],'final':means[-1],'drop':1-means[-1]/means[0],'fit':{'a':a,'k':k,'half_life_uses':math.log(2)/k if k else None,'utility_limit':a/(1-math.exp(-k)) if k else None},'observed':'6 vidéos dans une séance','unit':'Appréciation déclarée de la vidéo (0–10)','source':'https://doi.org/10.6084/m9.figshare.25000364.v1','paper':'https://pmc.ncbi.nlm.nih.gov/articles/PMC11964268/','license':'CC BY 4.0 · Schoeller et al.','locator':'CSV · FL_24_DO (ordre réel), colonnes « [code] video like ».','method':'Moyenne des notes par rang de visionnage, mêmes personnes aux six rangs. Ordre contrebalancé, vidéos différentes. Ajustement exponentiel aux six moyennes.','limit':'L’archive comporte 91 lignes et 90 séries complètes de notes ; l’article décrit 58 participants. Cette analyse porte sur la version publique et ne reproduit donc pas l’échantillon publié. Appréciation de clips ≠ utilité économique ni durée du marché. Les vidéos changent à chaque rang.'}

if __name__=='__main__':
 import sys
 folder=ROOT/'data/chills';folder.mkdir(exist_ok=True)
 if '--download' in sys.argv:
  from urllib.request import urlopen
  metadata=json.load(urlopen('https://api.figshare.com/v2/articles/25000364',timeout=30))
  for f in metadata['files']:
   if f['name'].endswith('.csv'):(folder/Path(f['name']).name).write_bytes(urlopen(f['download_url'],timeout=30).read(5000000))
 path=next(folder.glob('*.csv'));rows=list(csv.DictReader(path.open(encoding='utf-8-sig')));value=analyze(rows);value['sha256']=hashlib.sha256(path.read_bytes()).hexdigest()
 (ROOT/'output/chills-benefit.json').write_text(json.dumps(value,ensure_ascii=False,indent=2),encoding='utf-8')
 print(json.dumps({k:value[k] for k in ('participants','initial','final','drop','fit')}))
