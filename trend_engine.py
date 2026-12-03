from contextlib import contextmanager
"""Daily, evidence-first wellbeing radar. Public APIs, no scraping or invented history."""
import argparse
import calendar
import concurrent.futures
import datetime as dt
import hashlib
import json
import math
import os
from pathlib import Path
import re
import sqlite3
import threading
import time
import radar_research
import benefit_evidence
import utility_evidence
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent
DB = ROOT / 'data/trend-engine.sqlite3'
UTC = dt.timezone.utc
LOCK = threading.Lock()
JOB = {'running': False, 'done': 0, 'total': 0, 'message': 'Premier relevé à lancer.'}
SESSION_KEY = None
# These are queries to test, not a list of proclaimed trends.
CATALOG = [
 ('emotional-clips','Vidéos à frissons','"emotional videos"','aestheticchills',None,'content'),
 ('box-breathing','Respiration carrée','"box breathing"','boxbreathing',None,'consumption'),
 ('cyclic-sighing','Soupir cyclique','"cyclic sighing"','cyclicsighing',None,'consumption'),
 ('meditation-guided','Méditation de pleine conscience','"mindfulness meditation"','guidedmeditation',None,'content'),
 ('sleepmaxxing','Sleepmaxxing','sleepmaxxing','sleepmaxxing','Sleep','content'),
 ('sleep-stories','Histoires pour dormir','"sleep stories"','sleepstories','Sleep','content'),
 ('somatic','Exercices somatiques','"somatic exercise"','somatic','Somatics','content'),
 ('breathwork','Respiration guidée','breathwork','breathwork','Breathwork','content'),
 ('nervous-system','Réguler son système nerveux','"nervous system regulation"','nervoussystem','Autonomic_nervous_system','content'),
 ('asmr','ASMR','ASMR','asmr','ASMR','content'),
 ('creatine','Créatine','creatine','creatine','Creatine','consumption'),
 ('magnesium','Magnésium glycinate','"magnesium glycinate"','magnesium','Magnesium_glycinate','consumption'),
 ('cold-plunge','Bains froids','"cold plunge"','coldplunge','Cold_water_immersion','consumption'),
 ('red-light','Lumière rouge','"red light therapy"','redlighttherapy','Low-level_laser_therapy','consumption'),
 ('fibermaxxing','Fibermaxxing','fibermaxxing','fibermaxxing','Dietary_fiber','consumption'),
 ('peptides','Peptides BPC-157','"BPC-157"','bpc157','BPC-157','consumption'),
]
DOCS = {
 'bluesky':'https://docs.bsky.app/docs/api/app-bsky-feed-search-posts',
 'mastodon':'https://docs.joinmastodon.org/methods/tags/',
 'wikimedia':'https://doc.wikimedia.org/generated-data-platform/aqs/analytics-api/reference/page-views.html',
 'youtube':'https://developers.google.com/youtube/data/reference/search/list',
}

def now(): return dt.datetime.now(UTC)
def stamp(): return now().isoformat()
@contextmanager
def connect():
    DB.parent.mkdir(exist_ok=True)
    db=sqlite3.connect(DB,timeout=30); db.row_factory=sqlite3.Row
    db.executescript('''
    PRAGMA journal_mode=WAL;
    CREATE TABLE IF NOT EXISTS runs(id INTEGER PRIMARY KEY,started TEXT,ended TEXT,status TEXT);
    CREATE TABLE IF NOT EXISTS observations(run INTEGER,topic TEXT,source TEXT,payload TEXT,PRIMARY KEY(run,topic,source));
    CREATE TABLE IF NOT EXISTS profiles(day TEXT,did TEXT,payload TEXT,PRIMARY KEY(day,did));
    CREATE TABLE IF NOT EXISTS candidates(id TEXT PRIMARY KEY,label TEXT,query TEXT,authors INTEGER,evidence TEXT,discovered TEXT,tracked INTEGER DEFAULT 0);
    CREATE TABLE IF NOT EXISTS wiki(topic TEXT PRIMARY KEY,collected TEXT,payload TEXT);
    CREATE TABLE IF NOT EXISTS health(source TEXT PRIMARY KEY,status TEXT,detail TEXT,checked TEXT);
    ''')
    try:
        yield db
        db.commit()
    except BaseException:
        db.rollback();raise
    finally:db.close()

def request(base, params=None):
    url=base+('?' + urlencode(params) if params else '')
    with urlopen(Request(url,headers={'User-Agent':'MediawanStudentRadar/1.0 (public metadata; academic prototype)','Accept':'application/json'}),timeout=15) as r:
        raw=r.read(8_000_001)
        if len(raw)>8_000_000: raise ValueError('Réponse trop volumineuse')
        return json.loads(raw)

def youtube_key():
    if SESSION_KEY:return SESSION_KEY
    return os.environ.get('YOUTUBE_API_KEY')

def youtube_collect(key,run):
    """Official API data displayed verbatim, excluded from derived trend metrics."""
    for tid,label,query,*_ in CATALOG:
        d=request('https://www.googleapis.com/youtube/v3/search',{'key':key,'part':'snippet','type':'video','order':'date','maxResults':10,'q':query,'publishedAfter':(now()-dt.timedelta(days=28)).isoformat()})
        ids=[x['id']['videoId'] for x in d.get('items',[]) if x.get('id',{}).get('videoId')]
        items=request('https://www.googleapis.com/youtube/v3/videos',{'key':key,'part':'snippet,statistics','id':','.join(ids)}).get('items',[]) if ids else []
        videos=[{'id':v['id'],'url':'https://www.youtube.com/watch?v='+v['id'],'title':v['snippet']['title'],'channel':v['snippet']['channelTitle'],'channel_id':v['snippet']['channelId'],'published':v['snippet']['publishedAt'],'statistics':v.get('statistics',{})} for v in items]
        with connect() as db:db.execute('INSERT OR REPLACE INTO observations VALUES(?,?,?,?)',(run,tid,'youtube',json.dumps({'videos':videos,'collected':stamp(),'derived_metrics':False})))
    with connect() as db:
        db.execute("DELETE FROM observations WHERE source='youtube' AND run IN (SELECT id FROM runs WHERE started<?)",((now()-dt.timedelta(days=30)).isoformat(),))
        save_health(db,'youtube','ok','Relevés officiels affichés séparément ; aucune métrique dérivée ni contribution au classement. Conservation maximale 30 jours.')

def configure_youtube(key):
    global SESSION_KEY
    if not isinstance(key,str) or not re.fullmatch(r'AIza[0-9A-Za-z_-]{25,60}',key):raise ValueError('Clé YouTube invalide.')
    SESSION_KEY=key
    return {'configured':True,'storage':'Mémoire du serveur uniquement. Pour une configuration persistante, définir YOUTUBE_API_KEY sur le PC hôte.'}

def weeks(today=None):
    end=today or now().date()  # closed UTC days only
    return [(end-dt.timedelta(days=7*(i+1)),end-dt.timedelta(days=7*i)) for i in reversed(range(4))]

def bsky_window(query,start,end,limit=100):
    params={'q':query,'sort':'latest','since':str(start)+'T00:00:00Z','until':str(end)+'T00:00:00Z','limit':limit}
    d=request('https://api.bsky.app/xrpc/app.bsky.feed.searchPosts',params)
    if not isinstance(d.get('posts'),list): raise ValueError('Réponse Bluesky invalide')
    posts={}
    for p in d['posts']:
        record=p.get('record',{}); date=record.get('createdAt','')
        if not str(start)<=date[:10]<str(end): continue
        author=p.get('author',{}); uri=p.get('uri',''); handle=author.get('handle','')
        if not uri or not handle: continue
        posts[uri]={'id':uri,'day':date[:10],'author':author.get('did'),'handle':handle,
          'name':author.get('displayName') or handle,'text':record.get('text','')[:240],
          'url':f'https://bsky.app/profile/{handle}/post/{uri.rsplit("/",1)[-1]}',
          'likes':p.get('likeCount',0),'reposts':p.get('repostCount',0)}
    return {'start':str(start),'end':str(end),'posts':list(posts.values()),'count':len(posts),
      'capped':bool(d.get('cursor')),'query':query,'url':'https://api.bsky.app/xrpc/app.bsky.feed.searchPosts?'+urlencode(params)}

def mastodon_tag(tag):
    url='https://mastodon.social/api/v1/tags/'+quote(tag,safe='')
    d=request(url)
    if not isinstance(d.get('history'),list): raise ValueError('Historique indisponible')
    return {'url':url,'page':d.get('url',f'https://mastodon.social/tags/{tag}'),'history':d['history'],'scope':'Publications visibles depuis mastodon.social uniquement'}

def scientific_context(topic,query):
    with connect() as db:
        row=db.execute("SELECT payload FROM observations WHERE topic=? AND source='science' ORDER BY run DESC LIMIT 1",(topic,)).fetchone()
        if row:
            cached=json.loads(row['payload'])
            if (now()-dt.datetime.fromisoformat(cached['collected'])).days<14:return cached
    params={'query':query,'format':'json','pageSize':3,'resultType':'core'}
    value=request('https://www.ebi.ac.uk/europepmc/webservices/rest/search',params)
    refs=[{'title':p.get('title'),'url':'https://europepmc.org/article/'+p['source']+'/'+p['id'],'date':p.get('firstPublicationDate'),'doi':p.get('doi')} for p in value.get('resultList',{}).get('result',[]) if p.get('source') and p.get('id')]
    return {'references':refs,'collected':stamp(),'note':'Correspondance bibliographique à vérifier ; ni validation médicale ni preuve de tendance.'}

def wiki_history(topic,page):
    with connect() as db:
        row=db.execute('SELECT * FROM wiki WHERE topic=?',(topic,)).fetchone()
        if row and (now()-dt.datetime.fromisoformat(row['collected'])).days<7:return json.loads(row['payload'])
    end=now().date()-dt.timedelta(days=2); start=end-dt.timedelta(days=1095)
    url=f'https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/en.wikipedia.org/all-access/user/{quote(page,safe="")}/daily/{start:%Y%m%d}00/{end:%Y%m%d}00'
    d=request(url)
    rows=[{'day':x['timestamp'][:4]+'-'+x['timestamp'][4:6]+'-'+x['timestamp'][6:8],'value':x['views']} for x in d.get('items',[])]
    value={'url':url,'page':page,'rows':rows,'collected':stamp()}
    if not rows:raise ValueError('Historique vide')
    with connect() as db:db.execute('INSERT OR REPLACE INTO wiki VALUES(?,?,?)',(topic,stamp(),json.dumps(value)))
    return value

def analyze_windows(windows):
    """Never turn a failed/missing/censored baseline into a rise."""
    if len(windows)!=4:return {'eligible':False,'reason':'Quatre semaines comparables manquantes','score':None}
    counts=[w['count'] for w in windows]; old,recent=counts[-2:]
    comparable=not any(w['capped'] for w in windows)
    authors=len({p['author'] for p in windows[-1]['posts']})
    days=len({p['day'] for p in windows[-1]['posts']})
    growth=(recent/old-1) if old>=3 else None
    acceleration=(recent-old)-(old-counts[-3])
    persistent=sum(c>=3 for c in counts)
    rising=comparable and growth is not None and growth>=.3 and recent>=8 and authors>=5 and days>=3
    # Bounded components: different units never added directly. Score is a triage index, not probability.
    vector=[min(1,max(0,(growth or 0)/2)),min(1,max(0,acceleration/max(1,old))),days/7,min(1,authors/20)]
    score=round(100*sum(v*w for v,w in zip(vector,[.4,.15,.25,.2]))) if comparable and growth is not None else None
    reason='Progression répartie entre plusieurs auteurs' if rising else 'Échantillon plafonné : croissance non comparable' if not comparable else 'Base trop petite' if growth is None else 'Progression ou diffusion insuffisante'
    return {'eligible':rising,'reason':reason,'score':score,'growth':growth,'acceleration':acceleration,'active_days':days,'authors':authors,'persistent_weeks':persistent,'vector':vector,'comparable':comparable,'counts':counts}

def long_evidence(wiki):
    rows=wiki.get('rows',[])
    if len(rows)<730:return {'eligible':False,'months':len(rows)//30,'reason':'Moins de deux ans disponibles'}
    recent=rows[-365:]; prior=rows[-730:-365]
    if any((dt.date.fromisoformat(b['day'])-dt.date.fromisoformat(a['day'])).days!=1 for a,b in zip(rows[-730:],rows[-729:])):return {'eligible':False,'reason':'Jours manquants'}
    old=sum(r['value'] for r in prior); new=sum(r['value'] for r in recent)
    growth=new/old-1 if old else None
    months={}
    for r in recent:months.setdefault(r['day'][:7],[]).append(r['value'])
    coverage=sum(sum(v)>=30 for v in months.values())
    return {'eligible':growth is not None and growth>=.1 and coverage>=12,'growth':growth,'months':len(rows)//30,'reason':'Attention observée sur deux ans ; durée future inconnue','annual_recent':new,'annual_prior':old}

def mastodon_confirmation(value):
    today=now().date(); rows=[]
    for r in value.get('history',[]):
        day=dt.datetime.fromtimestamp(int(r['day']),UTC).date()
        if day<today: rows.append((day,int(r['uses'])))
    rows.sort()
    if len(rows)<6:return None
    old=sum(v for _,v in rows[-6:-3]); new=sum(v for _,v in rows[-3:])
    return {'prior':old,'recent':new,'growth':new/old-1 if old>=3 else None,'period':'3 jours clos contre 3 jours précédents'}

def project(axis,lane):
    if axis=='talents' and lane=='long':return {'format':'Documentaire ou collaboration récurrente à étudier','duration':'3 à 12 mois, estimation à confirmer','decision':'Examiner ses créations et tester une collaboration avant tout développement long.','condition':'Six mois de progression observée ne garantissent pas la notoriété future ; aucun casting automatique.'}
    if axis=='talents':return {'format':'Entretien ou test de collaboration','duration':'Test de 1 à 3 semaines, estimation','decision':'Examiner ses créations, puis contacter le talent après revue humaine.','condition':'L’audience ne prouve ni le talent artistique ni son adéquation à Mediawan.'}
    if lane=='long':return {'format':'Documentaire ou développement de série','duration':'6 à 18 mois, estimation ; film 2–3 ans seulement après validation dédiée','decision':'Ouvrir une étude de développement, puis vérifier l’intérêt à chaque étape.','condition':'Deux ans de passé ne garantissent pas deux ans de demande future. Aucun feu vert de film automatique.'}
    if lane=='short':return {'format':'Capsule sociale ou entretien court','duration':'2 à 10 jours de fabrication, estimation','decision':'Proposer un test éditorial rapide avant que le signal ne retombe.','condition':'Hausse récente observée ; sa durée future reste incertaine.'}
    return {'format':'Veille et vérification','duration':'Pas de calendrier de production recommandé','decision':'Attendre une progression vérifiable ou une seconde source concordante.','condition':'Un sujet populaire, scientifique ou ancien ne suffit pas à démontrer une nouvelle tendance.'}

def case_from(topic,payloads):
    tid,label,query,tag,page,axis=topic
    windows=payloads.get('bluesky',{}).get('windows',[]); a=analyze_windows(windows)
    wiki=payloads.get('wikimedia',{}); long=long_evidence(wiki)
    exact_page=tid in {'creatine','magnesium','cold-plunge','peptides','asmr','breathwork'}
    if wiki and not exact_page:long={**long,'eligible':False,'reason':'Page plus générale que le sujet : contexte uniquement, exclu du classement long.'}
    m=mastodon_confirmation(payloads.get('mastodon',{}))
    confirmations=(int(bool(m and m['growth'] is not None and m['growth']>0))+int(bool(long.get('eligible'))))
    lane='long' if a['eligible'] and long.get('eligible') and confirmations else 'short' if a['eligible'] else 'watch'
    collected=payloads.get('_collected',{}).get('bluesky')
    stale=not collected or (now()-dt.datetime.fromisoformat(collected)).total_seconds()>129600
    if stale:lane='watch';a={**a,'eligible':False,'score':None,'reason':'Relevé absent ou ancien : actualisation nécessaire'}
    growth=a.get('growth'); badge=(f'{growth:+.0%} de publications indexées en 7 jours' if a.get('comparable') and growth is not None else a['reason'])
    sources=[{'title':'Bluesky · '+w['start']+' au '+w['end']+' (borne exclue)','url':w['url'],'date':f"{w['count']} publications reçues · "+('plafond atteint' if w['capped'] else 'réponse non plafonnée')} for w in windows]
    if wiki:sources.append({'title':'Wikimedia · '+page,'url':wiki['url'],'date':wiki['collected']})
    if payloads.get('mastodon'):sources.append({'title':'Mastodon · #'+tag,'url':payloads['mastodon']['page'],'date':'Historique renvoyé par mastodon.social'})
    posts=[p for w in reversed(windows) for p in w['posts']]
    sources.extend({'title':p['handle']+' · '+p['text'][:110],'url':p['url'],'date':p['day']} for p in posts[:8])
    series=[{'label':w['start'],'value':w['count']} for w in windows]
    p=project(axis,lane)
    if lane!='watch':
        if axis=='consumption':
            p['decision']=('Tester une capsule qui confronte les promesses autour de « '+label+' » aux pratiques et aux preuves, avec un intervenant qualifié.' if lane=='short' else 'Étudier une enquête documentaire sur les usages de « '+label+' », les promesses commerciales et leurs limites.')
        else:
            p['decision']=('Tester un entretien ou un pilote numérique autour de « '+label+' », puis mesurer la réception.' if lane=='short' else 'Étudier un documentaire ou une série autour de « '+label+' », puis tester le concept auprès du public.')
    p['reference']='https://www.mediawan.com/en/mediawan'
    monthly={}
    for row in wiki.get('rows',[]):
        month=row['day'][:7];bucket=monthly.setdefault(month,{})
        bucket[row['day']]=row['value']
    # Exclude first/last partial months: don't manufacture a monthly collapse.
    long_series=[{'label':k,'value':sum(v.values())} for k,v in sorted(monthly.items()) if len(v)==calendar.monthrange(*map(int,k.split('-')))[1]]
    if lane=='long':
        series=long_series
    return {'id':'live-'+tid,'axes':[axis],'lane':lane,'title':label,'summary':a['reason'],
      'badge':badge,'observation':'4 semaines closes, requête identique ; comptes uniques et jours actifs vérifiés.',
      'unit':'Consultations Wikipédia par mois · page anglaise' if lane=='long' else 'Publications Bluesky indexées reçues par semaine · requête précise, tous pays',
      'histories':{'short':{'unit':'Publications Bluesky par semaine','series':[{'label':w['start'],'value':w['count']} for w in windows]},'long':{'unit':'Consultations Wikipédia par mois · page anglaise '+str(page),'note':'Page générale : contexte uniquement, pas la demande pour ce sujet.' if not exact_page else 'Historique du sujet ; la durée future reste inconnue.','series':long_series}},
      'series':series,'sources':sources,'project':p,'proposal':None,'comparison':None,
      'caution':'Échantillon de recherche, pas tout le réseau ni le public français. Intérêt ≠ achat, efficacité médicale ou demande de programme.',
      'engine':{'short':a,'long':long,'mastodon':m,'confirmations':confirmations,'query':query,'updated':collected,'source_dates':payloads.get('_collected',{}),'stale':stale},'score':a['score'],'youtube':payloads.get('youtube',{}).get('videos',[]),'science_refs':payloads.get('science',{}).get('references',[])}

def discover_legacy(posts):
    tags={}
    generic={'wellness','health','fitness','selfcare','mentalhealth','news','love','life','holidays','healthcare','wellnesswednesday','motivation','lifestyle','christmas','celebrities','showbiz','sports','crypto','politics','breakingnews'}|{t[3].lower() for t in CATALOG}
    for p in posts:
        for tag in re.findall(r'#([\w]{4,35})',p['text'].lower()):
            if tag in generic:continue
            bucket=tags.setdefault(tag,{});bucket[p['author']]=p['url']
    return [{'id':hashlib.sha256(k.encode()).hexdigest()[:12],'label':'#'+k,'query':k,'authors':len(v),'evidence':list(v.values())[:5]} for k,v in tags.items() if len(v)>=3]

# Discovery terms describe wellbeing, not presumed trends. New phrases must be
# supported by independent authors before measurement and human validation.
WELLBEING = re.compile(r'wellness|wellbeing|well-being|bien.être|sleep|sommeil|meditat|mindful|yoga|nutrition|somatic|breath|stress|longevity|selfcare|mental health',re.I)
PRODUCT = re.compile(r'creatine|magnesium|peptide|supplement|probiotic|collagen|fiber|fibre|protein|melatonin|bpc|sauna|cold.?plunge|red.?light',re.I)
FORMATS = re.compile(r'podcast|asmr|sleep.?stor|journaling|meditat|breathwork|somatic|sleepmax|sound.?bath|routine|yoga|pilates|mindful',re.I)
STOP = set('the and for with this that your you are have from about more will can not but our all just like how new get its into what when who they their has was les des une pour dans avec sur est pas plus tout vous nous qui que aux bien etre wellness health selfcare mental fitness news lifestyle christmas sale buy link shop discount crypto politics taking take com apple out back'.split())

def discover(posts):
    buckets={}
    known={t[2].strip('"').lower() for t in CATALOG}|{t[3].lower() for t in CATALOG}
    for p in posts:
        text=p.get('text','')
        if not WELLBEING.search(text):continue
        phrases=set(re.findall(r'#([\w]{4,35})',text.lower()))
        words=re.findall(r"[a-zA-ZÀ-ÿ][a-zA-ZÀ-ÿ-]{2,}",re.sub(r'https?://\S+','',text.lower()))
        for n in (2,3):
            phrases.update(' '.join(words[i:i+n]) for i in range(len(words)-n+1) if all(w not in STOP for w in words[i:i+n]))
        for phrase in phrases:
            if phrase in known or phrase in STOP or phrase in {'meditation','mindfulness','yoga'}:continue
            # A lexical domain gate bounds discovery noise; axis is tentative.
            if not (PRODUCT.search(phrase) or FORMATS.search(phrase)):continue
            bucket=buckets.setdefault(phrase,{})
            canonical=re.sub(r'https?://\S+|#\w+','',text.lower())
            canonical=re.sub(r'\s+',' ',canonical).strip()
            bucket[p['author']]=(p['url'],canonical)
    result=[]
    for phrase,authors in buckets.items():
        if len(authors)<3 or len({v[1] for v in authors.values()})<3:continue
        result.append({'id':hashlib.sha256(phrase.encode()).hexdigest()[:12], 'label':phrase, 'query':phrase,'authors':len(authors),'evidence':[v[0] for v in authors.values()][:5], 'axis':'consumption' if PRODUCT.search(phrase) else 'content'})
    return sorted(result,key=lambda c:(-c['authors'],c['label']))[:24]

def catalog():
    with connect() as db:rows=db.execute('SELECT id,label,query FROM candidates WHERE tracked IN (1,2) ORDER BY discovered DESC LIMIT 12').fetchall()
    return CATALOG+[(r['id'],r['label'],r['query'],r['query'].replace(' ',''),None,'content' if db_axis(r['id'])==1 else 'consumption') for r in rows if not set(r['query'].lower().split())&{'taking','take','com','apple','out','back'} and r['query'].lower().lstrip('#') not in {'meditation','mindfulness','yoga','wellness'}]

def db_axis(tid):
    with connect() as db:return db.execute('SELECT tracked FROM candidates WHERE id=?',(tid,)).fetchone()[0]

def track_candidate(tid,axis):
    if axis not in ('content','consumption'):raise ValueError('Axe invalide')
    with connect() as db:
        if not db.execute('SELECT id FROM candidates WHERE id=?',(tid,)).fetchone():raise ValueError('Candidat inconnu')
        db.execute('UPDATE candidates SET tracked=? WHERE id=?',(1 if axis=='content' else 2,tid))
    return {'tracked':True,'note':'Ce mot sera mesuré à la prochaine collecte ; il ne devient pas automatiquement une tendance.'}

def save_health(db,source,status,detail):db.execute('INSERT OR REPLACE INTO health VALUES(?,?,?,?)',(source,status,detail,stamp()))

def collect_topic(topic,run):
    tid,label,query,tag,page,axis=topic; results={}; errors=[]
    providers=[('bluesky',lambda:{'windows':[bsky_window(query,s,e) for s,e in weeks()]}),('mastodon',lambda:mastodon_tag(tag)),('science',lambda:scientific_context(tid,query))]
    if page:providers.append(('wikimedia',lambda:wiki_history(tid,page)))
    for source,fn in providers:
        try:results[source]=fn()
        except Exception as exc:errors.append((source,type(exc).__name__))
    with connect() as db:
        for source,value in results.items():db.execute('INSERT OR REPLACE INTO observations VALUES(?,?,?,?)',(run,tid,source,json.dumps(value,ensure_ascii=False)))
    return results,errors

def talent_profiles(posts):
    counts={}
    for p in posts:counts[p['author']]=counts.get(p['author'],0)+1
    result=[]
    for query in ['wellness','meditation','yoga','somatic','sleep','bien-être']:
        try:
            found=request('https://api.bsky.app/xrpc/app.bsky.actor.searchActors',{'q':query,'limit':8})
            for p in found.get('actors',[]):
                description=p.get('description','')
                if re.search(r'creator|créat|podcast|coach|youtub|author|writer|auteur|teacher|instructor',description,re.I):counts[p['did']]=100
        except Exception:pass
    for did in sorted(counts,key=counts.get,reverse=True)[:28]:
        try:
            p=request('https://public.api.bsky.app/xrpc/app.bsky.actor.getProfile',{'actor':did})
            if not re.search(r'creator|créat|podcast|coach|youtub|filmmaker|author|writer|auteur|journalist|teacher|instructor',p.get('description',''),re.I):continue
            if not re.search(r'wellness|wellbeing|well-being|bien.être|sleep|mindful|meditat|nutrition|holistic|health|yoga|somatic',p.get('description',''),re.I):continue
            if (p.get('followersCount') or 0)<20:continue
            value={k:p.get(k) for k in ['did','handle','displayName','description','followersCount','postsCount']}
            value['url']='https://bsky.app/profile/'+p['handle'];value['collected']=stamp();result.append(value)
        except Exception:continue
    return result

def restore_public_history():
    """Restore only previously published, dated follower counts on a clean host.
    No survey records, secrets, or inferred history enter the cloud job.
    """
    path=ROOT/'output/engine-live.json'
    if not path.exists():return
    try:seed=json.loads(path.read_text(encoding='utf-8'))
    except (ValueError,OSError):return
    with connect() as db:
        for c in seed.get('cases',[]):
            profile=c.get('engine',{}).get('profile')
            if not profile:continue
            for row in c.get('series',[]):
                day=row['label'][:10]
                try:dt.date.fromisoformat(day)
                except ValueError:continue
                value={**profile,'followersCount':row['value'],'collected':day+'T00:00:00+00:00','restored_date_precision':'day'}
                db.execute('INSERT OR IGNORE INTO profiles VALUES(?,?,?)',(day,profile['did'],json.dumps(value)))
        for c in seed.get('discoveries',[]):
            if not c.get('tracked'):continue
            db.execute('INSERT OR IGNORE INTO candidates VALUES(?,?,?,?,?,?,?)',(c['id'],c['label'],c['query'],c['authors'],json.dumps(c['evidence']),c['discovered'],c['tracked']))

def collect():
    if not LOCK.acquire(False):return False
    restore_public_history()
    topics=catalog()
    JOB.update(running=True,done=0,total=len(topics)+2,message='Collecte des API publiques…')
    try:
        with connect() as db:
            rid=db.execute('INSERT INTO runs(started,status) VALUES(?,?)',(stamp(),'running')).lastrowid
        success={}; failures={}
        with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
            futures={pool.submit(collect_topic,t,rid):t for t in topics}
            for f in concurrent.futures.as_completed(futures):
                t=futures[f];results,errors=f.result();JOB['done']+=1;JOB['message']='Mesures · '+t[1]
                for source in results:success[source]=success.get(source,0)+1
                for source,error in errors:failures[source]=failures.get(source,0)+1
        try:
            s=now().date()-dt.timedelta(days=14)
            broad={'posts':[],'start':str(s),'end':str(now().date()),'query':'wellness / bien-être / selfcare','capped':True}
            for term in ['wellness','bien-être','selfcare','sleep podcast','guided meditation','longevity','somatic exercise','supplements']:
                broad['posts']+=bsky_window(term,s,now().date())['posts']
            broad['posts']=list({p['id']:p for p in broad['posts']}.values())
            related=[]
            with connect() as db:
                for r in db.execute("SELECT payload FROM observations WHERE run=? AND source='bluesky' AND topic!='discovery'",(rid,)):
                    for w in json.loads(r['payload']).get('windows',[]):related+=w['posts']
            candidates=discover(broad['posts']+related);profiles=talent_profiles(broad['posts'])
            with connect() as db:
                for c in candidates:db.execute('INSERT INTO candidates VALUES(?,?,?,?,?,?,0) ON CONFLICT(id) DO UPDATE SET authors=excluded.authors,evidence=excluded.evidence',(c['id'],c['label'],c['query'],c['authors'],json.dumps(c['evidence']),stamp()))
                for p in profiles:db.execute('INSERT OR REPLACE INTO profiles VALUES(?,?,?)',(str(now().date()),p['did'],json.dumps(p)))
                db.execute('INSERT OR REPLACE INTO observations VALUES(?,?,?,?)',(rid,'discovery','bluesky',json.dumps(broad)))
            # Automatically measure the best new candidates in this same run.
            measured={t[0] for t in topics}
            fresh=[c for c in candidates if c['id'] not in measured][:6]
            JOB['total']+=len(fresh)
            for c in fresh:
                JOB['message']='Nouveau signal · '+c['label']
                results,errors=collect_topic((c['id'],c['label'],c['query'],c['query'].replace(' ',''),None,c['axis']),rid)
                with connect() as db:db.execute('UPDATE candidates SET tracked=? WHERE id=?',(1 if c['axis']=='content' else 2,c['id']))
                for source in results:success[source]=success.get(source,0)+1
                for source,error in errors:failures[source]=failures.get(source,0)+1
                JOB['done']+=1
        except Exception:failures['discovery']=1
        with connect() as db:
            for source in set(success)|set(failures):save_health(db,source,'ok' if not failures.get(source) else 'partial' if success.get(source) else 'error',f"{success.get(source,0)} sujets reçus ; {failures.get(source,0)} échecs. Dernier relevé réussi conservé, jamais remplacé par zéro.")
            if not youtube_key():save_health(db,'youtube','disconnected','Connecteur officiel disponible ; clé à fournir pour les relevés. Aucun score dérivé de YouTube sans autorisation dédiée.')
        if youtube_key():
            try:youtube_collect(youtube_key(),rid)
            except Exception:
                with connect() as db:save_health(db,'youtube','error','Requête refusée, quota ou connexion ; clé masquée et relevé précédent conservé.')
        with connect() as db:
            db.execute('UPDATE runs SET ended=?,status=? WHERE id=?',(stamp(),'ok' if not failures else 'partial',rid))
        JOB.update(message='Collecte terminée · résultats recalculés.',done=JOB['total'],running=False);export();return True
    finally:JOB['running']=False;LOCK.release()

def talent_cases(db):
    values=[]
    for didrow in db.execute('SELECT DISTINCT did FROM profiles'):
        rows=db.execute('SELECT * FROM profiles WHERE did=? ORDER BY day',(didrow['did'],)).fetchall();p=json.loads(rows[-1]['payload']);old=json.loads(rows[0]['payload'])
        days=(dt.date.fromisoformat(rows[-1]['day'])-dt.date.fromisoformat(rows[0]['day'])).days
        old_count=old.get('followersCount') or 0;new_count=p.get('followersCount') or 0
        growth=new_count/old_count-1 if old_count>=20 and days>=7 else None
        rising=growth is not None and growth>=.1 and new_count-old_count>=20
        stale=(now()-dt.datetime.fromisoformat(p['collected'])).total_seconds()>129600
        if stale:rising=False
        baseline=[r for r in rows if (dt.date.fromisoformat(rows[-1]['day'])-dt.date.fromisoformat(r['day'])).days>=90]
        baseline_count=(json.loads(baseline[-1]['payload']).get('followersCount') or 0) if baseline else 0
        durable=rising and days>=180 and len(rows)>=26 and baseline_count>=20 and new_count/baseline_count>=1.1
        lane='long' if durable else 'short' if rising else 'watch'
        title=p.get('displayName') or p['handle'];pr=project('talents',lane)
        values.append({'id':'talent-'+hashlib.sha256(p['did'].encode()).hexdigest()[:12],'axes':['talents'],'lane':lane,'title':title,'summary':'Créateur déclaré dans sa biographie publique. Adéquation bien-être à vérifier sur ses créations.','badge':f'{growth:+.0%} abonnés en {days} jours' if growth is not None else f'{new_count:,} abonnés · premier repérage',
          'unit':'Abonnés Bluesky relevés quotidiennement','series':[{'label':r['day'],'value':json.loads(r['payload']).get('followersCount') or 0} for r in rows],
          'observation':f'{len(rows)} relevés, {days} jours. Au moins 7 jours nécessaires pour qualifier une progression.',
          'caution':'Une bio déclarative ne valide ni une expertise santé ni une qualité artistique. Revue humaine avant contact.',
          'sources':[{'title':p['handle'],'url':p['url'],'date':p['collected']}],'project':pr,'proposal':None,'comparison':None,'score':round(min(100,growth*100)) if rising else None,'engine':{'profile':p,'tracking_days':days,'updated':p['collected']}})
    return values

def snapshot():
    with connect() as db:
        db.execute("DELETE FROM observations WHERE source='youtube' AND run IN (SELECT id FROM runs WHERE started<?)",((now()-dt.timedelta(days=30)).isoformat(),))
        cases=[]
        for t in catalog():
            payloads={}
            for source in ['bluesky','mastodon','wikimedia','youtube','science']:
                row=db.execute('SELECT o.payload,r.ended FROM observations o JOIN runs r ON r.id=o.run WHERE o.topic=? AND o.source=? AND r.ended IS NOT NULL ORDER BY run DESC LIMIT 1',(t[0],source)).fetchone()
                if row:
                    payloads[source]=json.loads(row['payload'])
                    payloads.setdefault('_collected',{})[source]=row['ended']
            if payloads or t[0] in ('cyclic-sighing','meditation-guided','emotional-clips','box-breathing'):cases.append(case_from(t,payloads))
        # A fresh cloud runner may lose one provider. Preserve dated public
        # cases missing from this run instead of silently erasing them.
        previous_path=ROOT/'output/engine-live.json'
        if previous_path.exists():
            try:
                previous=json.loads(previous_path.read_text(encoding='utf-8'))
                present={c['id'] for c in cases}
                valid={'live-'+t[0] for t in catalog()}
                for c in previous.get('cases',[]):
                    if c['id'] not in present and c['id'] in valid:
                        c['embedded_case']=True
                        collected=c.get('engine',{}).get('updated')
                        if not collected or (now()-dt.datetime.fromisoformat(collected)).total_seconds()>129600:
                            c['lane']='watch';c['score']=None;c['project']=project(c['axes'][0],'watch')
                            c['summary']='Dernier relevé réussi ancien : nouvelle mesure nécessaire.'
                        cases.append(c)
            except (ValueError,TypeError):pass
        cases+=talent_cases(db)
        for c in cases:
            u=utility_evidence.summary(c['id'])
            c['utility']={k:u[k] for k in ('participants','paired_reports','signal','retention','interpretation')}
            # Utility informs the decision, never fabricates a collective lifetime.
            if u['signal']=='fast_decay':
                c['project']['decision']='Privilégier un test court : le panel déclare une lassitude rapide. '+c['project']['decision']
                if c['lane']=='long':
                    c['lane']='watch';c['score']=None;c['project']=project(c['axes'][0],'watch')
                    c['summary']='Historique durable mais lassitude rapide du panel : contradiction à examiner.'
        documents=[]
        for row in db.execute("SELECT o.topic,o.payload FROM observations o JOIN runs r ON r.id=o.run WHERE o.source='bluesky' AND r.ended IS NOT NULL AND r.started>?",((now()-dt.timedelta(days=30)).isoformat(),)):
            payload=json.loads(row['payload'])
            for window in payload.get('windows',[]):
                documents.extend((row['topic'],p) for p in window.get('posts',[]))
        benefit_evidence.attach(cases)
        research_count=radar_research.rebuild(cases,documents)
        cases.sort(key=lambda c:(c['lane']=='watch',-(c.get('score') or 0),c['title']))
        run=db.execute('SELECT * FROM runs ORDER BY id DESC LIMIT 1').fetchone()
        seed_path=ROOT/'output/engine-live.json'
        if not cases and seed_path.exists():
            try:
                seed=json.loads(seed_path.read_text(encoding='utf-8'))
                if seed.get('cases'):
                    seed['job']=dict(JOB);seed['embedded_snapshot']=True;seed['last_attempt']=dict(run) if run else None
                    for c in seed['cases']:
                        collected=c.get('engine',{}).get('updated')
                        if collected and (now()-dt.datetime.fromisoformat(collected)).total_seconds()>129600:
                            c['lane']='watch';c['score']=None;c['summary']='Relevé embarqué ancien : actualiser avant toute décision.'
                    return seed
            except (ValueError,TypeError):pass
        return {'cases':cases,'run':dict(run) if run else None,'job':dict(JOB),'health':[dict(r) for r in db.execute('SELECT * FROM health')],
          'discoveries':[{**dict(r),'evidence':json.loads(r['evidence'])} for r in db.execute('SELECT * FROM candidates ORDER BY authors DESC LIMIT 12')],
          'research':{'documents':research_count,'method':'BM25 · synthèse extractive sourcée, sans LLM payant'},'generated_at':stamp(),'next_check':'Local : toutes les 24 h avec le serveur ouvert, rattrapage au redémarrage. GitHub : collecte programmée chaque jour à 06:15 UTC (déclenchement possiblement retardé), dernier JSON dans le dépôt.',
          'docs':DOCS,'method':'Indice de priorité, pas probabilité : croissance40%, accélération15%, jours actifs25%, auteurs20%, normalisés entre0 et1. Échantillon plafonné ou base<3 : pas de score. Court terme si +30%, au moins8 posts,5 auteurs,3 jours actifs ; long terme seulement avec progression sociale et historique Wikimedia≥2 ans en hausse≥10%.',
          'definitions':{'content':'Thèmes, univers et formats du bien-être','consumption':'Produits et pratiques de bien-être discutés ; aucun achat mesuré','talents':'Créateurs publics à examiner ; progression suivie sur plusieurs relevés'},
          'limits':['Pas de prédiction certaine ni de probabilité de succès.','Bluesky et une instance Mastodon ne représentent pas TikTok, la France ou tout Internet.','Wikimedia sert de contexte long, jamais de preuve d’achat.','Les données scientifiques ne déterminent pas le score.','Les sujets sans progression restent en veille, pas présentés comme nouvelles tendances.']}

def export():
    value=snapshot();path=ROOT/'output/engine-live.json';temp=path.with_suffix('.tmp');temp.write_text(json.dumps(value,ensure_ascii=False,indent=2),encoding='utf-8');temp.replace(path)

def start():
    if JOB['running']:return False
    threading.Thread(target=collect,daemon=True).start();return True

def scheduler():
    while True:
        try:
            with connect() as db:row=db.execute('SELECT ended FROM runs WHERE ended IS NOT NULL ORDER BY id DESC LIMIT 1').fetchone()
            if not row or (now()-dt.datetime.fromisoformat(row['ended'])).total_seconds()>=86400:start()
        except Exception:pass
        time.sleep(60)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--collect',action='store_true');args=p.parse_args()
    if args.collect:collect()
    print(json.dumps({'job':JOB,'run':snapshot()['run'],'cases':len(snapshot()['cases'])},ensure_ascii=False))
