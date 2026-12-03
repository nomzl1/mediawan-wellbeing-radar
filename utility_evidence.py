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
    return {'participants':len(people),'observations':len(rows),'paired_reports':sum(map(len,gains.values())),
      'series':[{'q':q,'gain':sum(v)/len(v),'n':len(v)} for q,v in sorted(gains.items())],
      'note':'Gain déclaré par la même personne entre q et q+1 répétitions. Échelle subjective 0–100, comparaisons exploratoires. Aucun effet causal ni horizon de tendance déduit.'}
