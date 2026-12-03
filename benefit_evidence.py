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
 for tid,group,label,axis in [('cyclic-sighing','Slow Breathing','Soupir cyclique','consumption'),('meditation-guided','Mindful Meditation','Méditation de pleine conscience','content'),('box-breathing','Box Breathing','Respiration carrée','consumption')]:
  c=by_id.get('live-'+tid);g=study.get('groups',{}).get(group)
  if not c or not g:continue
  c['utility_evidence']={'kind':'benefit_proxy','label':'Utilité marginale estimée','pattern':'Bénéfice croissant' if g['change_ci95'][0]>0 else 'Bénéfice moyen maintenu · incertain','unit':g['unit'],'series':g['weeks'],'participants':g['participants'],'observed':'28 jours','confidence':'Exploratoire ; cohorte sélectionnée, sans validation prédictive','hypothesis':'long','hypothesis_label':'Long terme · estimation','initial':g['initial'],'final':g['final'],'ci95':g['change_ci95'],'method':study['method'],'limit':study['limit'],'source':study['source'],'paper':study['paper'],'locator':'Classeur Sheet1 · colonnes B (jour), C (groupe), D/F (PANAS avant/après), J (minutes).','source_group':group}
  c['lane']='long';c['duration_hypothesis']=True
  c['summary']='Bénéfice par séance observé pendant 28 jours ; durée collective non prédite.'
  c['project']={'format':'Pilote documentaire, puis étude d’un projet long','duration':'Pilote : 2 à 4 semaines, estimation','decision':'Tester un sujet sur « '+label+' » et vérifier sa réception avant de financer un développement long.','condition':'Hypothèse à vérifier : 28 jours ne garantissent pas l’intérêt pendant les 2–3 ans d’un film.'}
 chills=load('chills-benefit.json')
 c=by_id.get('live-emotional-clips')
 if c and chills:
  c['utility_evidence']={**chills,'kind':'benefit_proxy','label':'Utilité marginale estimée','pattern':f"Appréciation en baisse de {chills['drop']:.0%}",'hypothesis':'short','hypothesis_label':'Court terme · estimation','confidence':f"{chills['participants']} séries complètes · six vidéos",'source_group':'Archive Figshare · analyse indépendante'}
  c['lane']='short';c['duration_hypothesis']=True;c['summary']='L’appréciation moyenne s’érode au fil des six visionnages.'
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
    source=c['utility_evidence']['source'];c['sources']=[s for s in c['sources'] if s['url']!=source]
    c['sources'].append({'title':'Données du calcul','url':source,'date':'Archive publique · voir protocole','locator':c['utility_evidence']['locator'],'kind':'dataset'})
  c['sources'].sort(key=lambda s:0 if s.get('kind')=='forum' else 1)
 concepts={
 'live-magnesium':('Le sommeil en gélule ?','Enquête numérique · 8 minutes','2 à 3 semaines','Une journaliste confronte les promesses du magnésium à trois expériences opposées et aux explications d’un pharmacologue.'),
 'live-cyclic-sighing':('À bout de souffle','Documentaire de société · 52 minutes','6 à 9 mois, après validation','Trois personnes racontent leurs routines contre le stress. Une enquête suit l’écart entre promesses virales, pratiques quotidiennes et recherches.'),
 'live-meditation-guided':('Les nuits des autres','Fiction · long métrage de 90 minutes','18 à 30 mois · développement conditionnel','Une comédienne devient la voix vedette d’une application de sommeil. Tandis qu’elle apaise les nuits des autres, sa propre vie se désagrège.'),
 'live-emotional-clips':('Encore un frisson','Collection sociale · 6 × 60 secondes','1 à 2 semaines','Tester six récits émotionnels autonomes, avec une seule montée narrative par épisode. Comparer complétion et envie de revoir, plutôt que multiplier les stimuli dans une même vidéo.'),
 'live-box-breathing':('Le marché du calme','Enquête documentaire · 52 minutes','6 à 9 mois, après validation','Des applications aux coachs et objets connectés : suivre la façon dont les routines respiratoires deviennent des produits et vérifier leurs promesses.')}
 for c in cases:
  if c['id'] in concepts:
   title,format_,duration,pitch=concepts[c['id']]
   c['editorial_concept']={'title':title,'format':format_,'pitch':pitch}
   if c['id']=='live-meditation-guided':
    url='https://www.nccih.nih.gov/research/national-health-interview-survey-2022/graph-titled-meditation-use-20-year-trends'
    c['sources']=[s for s in c['sources'] if s['url']!=url]
    c['sources'].append({'title':'NCCIH · pratique de la méditation aux États-Unis, 2002–2022','url':url,'date':'Enquête NHIS 2022','locator':'Description du graphique · valeurs 2002 et 2022','excerpt':'7,5 % en 2002 et 17,3 % en 2022. Contexte de diffusion de la pratique, pas audience française ni demande pour ce film.','kind':'context'})
   c['project']={'format':format_,'duration':duration,'decision':pitch,'condition':'Proposition originale pour Mediawan, à valider éditorialement. Les délais sont estimatifs ; les mesures d’usage ne garantissent pas l’audience future.'}
 talent_projects={
 'talent-7a07d601241c':('Podcasts by Beth','La voix qui apaise','Audition audio · 3 × 5 minutes','1 à 2 semaines','Tester trois textes originaux de relaxation, comparer l’écoute complète et demander si le public souhaite réécouter.'),
 'talent-6958b19ae4e2':('Christine Serfozo','Le corps prend la parole','Portrait documentaire · 8 minutes','2 à 4 semaines','Filmer une séance de création dansée et un entretien sur son approche somatique. Évaluer sa présence à l’écran et sa capacité de récit.'),
 'talent-0809ddb83f60':('Stephanie Bonheur & Bien-être','Une voix pour la nuit','Essai de narration · 3 minutes','1 à 2 semaines','Proposer un test de voix sur un récit original du soir ; vérifier diction, rythme, droits et réception du public.')}
 for c in cases:
  if c['id'] in talent_projects:
   name,title,format_,duration,pitch=talent_projects[c['id']]
   c['talent_candidate']=True;c['summary']='Créateur identifié dans sa biographie publique ; progression de notoriété encore à suivre.'
   c['editorial_concept']={'title':title,'format':format_,'pitch':pitch}
   if c['id']=='live-meditation-guided':
    url='https://www.nccih.nih.gov/research/national-health-interview-survey-2022/graph-titled-meditation-use-20-year-trends'
    c['sources']=[s for s in c['sources'] if s['url']!=url]
    c['sources'].append({'title':'NCCIH · pratique de la méditation aux États-Unis, 2002–2022','url':url,'date':'Enquête NHIS 2022','locator':'Description du graphique · valeurs 2002 et 2022','excerpt':'7,5 % en 2002 et 17,3 % en 2022. Contexte de diffusion de la pratique, pas audience française ni demande pour ce film.','kind':'context'})
   c['project']={'format':format_,'duration':duration,'decision':pitch,'condition':'Proposition d’essai, pas une collaboration annoncée. L’utilité du talent et sa progression ne sont pas encore mesurées.'}
 return cases
