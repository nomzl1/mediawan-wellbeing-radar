"""Attach separately labelled benefit proxies and manually reviewed forum references."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parent

def load(name):
 try:return json.loads((ROOT/'output'/name).read_text(encoding='utf-8'))
 except (ValueError,OSError):return {}

def attach(cases):
 study=load('public-benefit.json');forums=load('forum-references.json').get('topics',{})
 by_id={c['id']:c for c in cases}
 for tid,group,label,axis in [('cyclic-sighing','Slow Breathing','Soupir cyclique','consumption'),('meditation-guided','Mindful Meditation','Méditation de pleine conscience','content')]:
  c=by_id.get('live-'+tid);g=study.get('groups',{}).get(group)
  if not c or not g:continue
  c['utility_evidence']={'kind':'benefit_proxy','label':'Utilité marginale estimée','pattern':'Bénéfice croissant' if g['change_ci95'][0]>0 else 'Bénéfice moyen maintenu · incertain','unit':g['unit'],'series':g['weeks'],'participants':g['participants'],'observed':'28 jours','confidence':'Exploratoire ; cohorte sélectionnée, sans validation prédictive','hypothesis':'long','hypothesis_label':'Long terme · estimation','initial':g['initial'],'final':g['final'],'ci95':g['change_ci95'],'method':study['method'],'limit':study['limit'],'source':study['source'],'paper':study['paper'],'locator':'Classeur Sheet1 · colonnes B (jour), C (groupe), D/F (PANAS avant/après), J (minutes).','source_group':group}
  c['lane']='long';c['duration_hypothesis']=True
  c['summary']='Bénéfice par séance observé pendant 28 jours ; durée collective non prédite.'
  c['project']={'format':'Pilote documentaire, puis étude d’un projet long','duration':'Pilote : 2 à 4 semaines, estimation','decision':'Tester un sujet sur « '+label+' » et vérifier sa réception avant de financer un développement long.','condition':'Hypothèse à vérifier : 28 jours ne garantissent pas l’intérêt pendant les 2–3 ans d’un film.'}
 for c in cases:
  tid=c['id'].removeprefix('live-')
  c['forums']=forums.get(tid,[])
  if tid=='magnesium' and c['forums']:
   trajectories=[r['trajectory'] for r in c['forums'] if r['trajectory'] in ('decline','maintained')]
   declines=trajectories.count('decline')
   c['utility_evidence']={'kind':'qualitative','label':'Utilité marginale estimée','pattern':'Baisse rapportée · récits contradictoires','unit':'Trajectoires déclarées, sans score de satisfaction inventé','series':[],'participants':len(trajectories),'declines':declines,'observed':'1 semaine à 2 ans selon le récit','confidence':'Estimation qualitative · récits contradictoires','hypothesis':'short','hypothesis_label':'Court terme · estimation','method':'Codage qualitatif du message initial : baisse seulement si un même récit décrit un bénéfice initial puis sa perte. Un récit de maintien est conservé comme contre-exemple. Aucun niveau U(q) ni taux de décroissance numérique n’est imputé.','limit':'2 récits de baisse et 1 de maintien. Ce repérage ne mesure pas une utilité marginale au sens économique et ne démontre ni l’effet du produit ni la durée du marché.','source':c['forums'][0]['url'],'locator':c['forums'][0]['locator']}
   c['lane']='short';c['duration_hypothesis']=True
   c['summary']='Deux récits décrivent une érosion du bénéfice ; un troisième rapporte son maintien.'
   c['project']={'format':'Capsule d’enquête ou entretien contradictoire','duration':'2 à 10 jours, estimation','decision':'Tester un sujet sur les promesses et les expériences divergentes autour du magnésium, avec une personne qualifiée.','condition':'Format court de vérification ; aucune recommandation de consommation ni durée de tendance démontrée.'}
  if c.get('utility_evidence'):
   for ref in c['forums']:
    c['sources']=[s for s in c['sources'] if s['url']!=ref['url']]
    c['sources'].append({'title':'Forum · '+ref['title'],'url':ref['url'],'date':ref['date'],'locator':ref['locator'],'excerpt':ref['excerpt'],'kind':'forum'})
   if c['utility_evidence']['kind']=='benefit_proxy':
    c['sources'].append({'title':'Données anonymisées · Balban et al.','url':study['source'],'date':'2023 · CC0-1.0','locator':c['utility_evidence']['locator'],'kind':'dataset'})
  c['sources'].sort(key=lambda s:0 if s.get('kind')=='forum' else 1)
 return cases
