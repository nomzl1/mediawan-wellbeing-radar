from contextlib import contextmanager
"""Voluntary anonymous repeated utility reports; never inferred from API traffic."""
import csv
import io
import json
import re
import sqlite3
from pathlib import Path
DB=Path(__file__).resolve().parent/'data/utility-evidence.sqlite3'

@contextmanager
def connect():
    db=sqlite3.connect(DB)
    db.execute('CREATE TABLE IF NOT EXISTS reports(topic TEXT,participant TEXT,q INTEGER,u REAL,PRIMARY KEY(topic,participant,q))')
    try:
        yield db
        db.commit()
    except BaseException:
        db.rollback();raise
    finally:db.close()

def import_csv(topic,text):
    if not isinstance(topic,str) or not re.fullmatch(r'[a-z0-9-]{1,80}',topic):raise ValueError('Sujet invalide')
    if not isinstance(text,str) or len(text)>200000:raise ValueError('CSV invalide')
    reader=csv.DictReader(io.StringIO(text));rows=[]
    if reader.fieldnames!=['participant','repetitions','utilite_totale']:raise ValueError('Colonnes attendues : participant,repetitions,utilite_totale')
    for r in reader:
        code=r['participant']
        if not re.fullmatch(r'P[0-9]{3,6}',code):raise ValueError('Utiliser des codes anonymes P001, P002… jamais des noms.')
        q=int(r['repetitions']);u=float(r['utilite_totale'])
        if not 0<=q<=100 or not 0<=u<=100:raise ValueError('Répétitions et utilité doivent être entre 0 et 100.')
        rows.append((topic,code,q,u))
        if len(rows)>1000:raise ValueError('1000 lignes maximum')
    if not rows:raise ValueError('CSV vide')
    with connect() as db:db.executemany('INSERT OR REPLACE INTO reports VALUES(?,?,?,?)',rows)
    return summary(topic)

def summary(topic):
    with connect() as db:rows=db.execute('SELECT participant,q,u FROM reports WHERE topic=? ORDER BY participant,q',(topic,)).fetchall()
    people={};gains={}
    for person,q,u in rows:people.setdefault(person,{})[q]=u
    for measures in people.values():
        for q,u in measures.items():
            if q+1 in measures:gains.setdefault(q,[]).append(measures[q+1]-u)
    series=[{'q':q,'gain':sum(v)/len(v),'n':len(v)} for q,v in sorted(gains.items())]
    # Compare identical participant cohorts over at least three consecutive gains.
    cohort=[]
    for m in people.values():
        qs=sorted(m)
        if len(qs)>=4 and all(b-a==1 for a,b in zip(qs,qs[1:])):
            deltas=[m[b]-m[a] for a,b in zip(qs,qs[1:])]
            if deltas[0]>0:cohort.append((deltas[0],deltas[-1]))
    retention=sum(b/a for a,b in cohort)/len(cohort) if len(cohort)>=5 else None
    signal='insufficient' if retention is None else 'fast_decay' if retention<.5 else 'maintained' if retention>=.8 else 'mixed'
    interpretation={'insufficient':'Au moins 5 participants avec 4 relevés consécutifs nécessaires.','fast_decay':'Gain final inférieur à la moitié du gain initial : lassitude rapide dans ce panel. Favorise un test court.','maintained':'Au moins 80 % du gain initial conservé : bénéfice maintenu dans ce panel. Soutient l’hypothèse durable, à croiser avec les historiques.','mixed':'Érosion intermédiaire : durée indéterminée.'}[signal]
    return {'signal':signal,'retention':retention,'cohort':len(cohort),'interpretation':interpretation,'participants':len(people),'observations':len(rows),'paired_reports':sum(map(len,gains.values())),
      'series':[{'q':q,'gain':sum(v)/len(v),'n':len(v)} for q,v in sorted(gains.items())],
      'note':'Gain déclaré par la même personne entre q et q+1 répétitions. Échelle subjective 0–100, comparaisons exploratoires. Aucun effet causal ni horizon de tendance déduit.'}
