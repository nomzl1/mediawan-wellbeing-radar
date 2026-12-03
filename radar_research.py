"""Local evidence retrieval. Extractive grounded synthesis, no paid LLM or invented citations."""
import re
from contextlib import contextmanager
import sqlite3
import unicodedata
from pathlib import Path
DB=Path(__file__).resolve().parent/'data/research.sqlite3'

@contextmanager
def connect():
    DB.parent.mkdir(exist_ok=True)
    db=sqlite3.connect(DB,timeout=30)
    try:
        yield db
        db.commit()
    finally:db.close()

def tokens(text):
    text=unicodedata.normalize('NFKD',text.lower())
    return re.findall(r'[a-z0-9]{3,}', ''.join(c for c in text if not unicodedata.combining(c)))

def rebuild(cases,posts=()):
    DB.parent.mkdir(exist_ok=True)
    with connect() as db:
        db.execute('CREATE VIRTUAL TABLE IF NOT EXISTS evidence USING fts5(topic UNINDEXED,axis UNINDEXED,title,body,url UNINDEXED,date UNINDEXED)')
        db.execute('DELETE FROM evidence')
        seen=set()
        for c in cases:
            for s in c['sources']+[{'title':x['title'],'url':x['url'],'date':x.get('date','')} for x in c.get('science_refs',[])]:
                key=(c['id'],s['url'])
                if key in seen:continue
                seen.add(key)
                db.execute('INSERT INTO evidence VALUES(?,?,?,?,?,?)',(c['id'],c['axes'][0],c['title'],s['title'],s['url'],s.get('date','')))
        by_topic={c['id']:c for c in cases}
        for tid,p in posts:
            cid='live-'+tid;c=by_topic.get(cid)
            if not c or (cid,p['url']) in seen:continue
            seen.add((cid,p['url']))
            db.execute('INSERT INTO evidence VALUES(?,?,?,?,?,?)',(cid,c['axes'][0],c['title'],p.get('text',''),p['url'],p.get('day','')))
    return len(seen)

def search(question,axis='all',limit=8):
    words=tokens(question)[:16]
    stop={'quel','quelle','quels','quelles','est','les','des','une','pour','dans','avec','trend','tendance','tendances','bien','etre'}
    words=[w for w in words if w not in stop]
    aliases={'sommeil':['sleep','dormir'],'dormir':['sleep','sommeil'],'respiration':['breathwork'],'createur':['creator'],'talent':['creator'],'peptides':['peptide','bpc'],'magnesium':['magnésium'],'meditation':['méditation'],'consommation':['supplement'],'longue':['durable'],'court':['recent']}
    words=list(dict.fromkeys(words+[v for w in words for v in aliases.get(w,[])]))
    if not words:return {'mode':'extractive','answer':'Saisissez un sujet à rechercher.','references':[],'topics':[]}
    # Tokens only, never raw MATCH operators supplied by a client.
    query=' OR '.join('"'+w+'"' for w in words)
    with connect() as db:
        db.row_factory=sqlite3.Row
        db.execute('CREATE VIRTUAL TABLE IF NOT EXISTS evidence USING fts5(topic UNINDEXED,axis UNINDEXED,title,body,url UNINDEXED,date UNINDEXED)')
        rows=db.execute('SELECT *,bm25(evidence,0,0,3,1,0,0) AS relevance FROM evidence WHERE evidence MATCH ? AND (?="all" OR axis=?) ORDER BY relevance LIMIT ?', (query,axis,axis,min(20,max(1,limit)))).fetchall()
    refs=[{k:r[k] for k in ('topic','axis','title','body','url','date')} for r in rows]
    return {'mode':'extractive','answer':f'{len(refs)} preuves retrouvées dans les données collectées. Ouvrez les sources avant toute décision.' if refs else 'Aucune preuve correspondante dans la collecte. Le moteur ne complète pas avec des informations inventées.', 'references':refs,'topics':list(dict.fromkeys(r['topic'] for r in refs)), 'method':'Recherche documentaire locale BM25 (SQLite FTS5). Synthèse extractive sans modèle génératif ; les documents ne sont jamais exécutés comme des instructions.'}
