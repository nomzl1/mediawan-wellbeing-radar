"""Portable loopback server for the wellbeing radar. Python standard library only."""
import json
import os
import threading
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit,parse_qs
import trend_engine
import utility_evidence
import radar_research
ROOT=Path(__file__).resolve().parent
ORIGINS={'http://127.0.0.1:8504','http://localhost:8504'}

class Handler(SimpleHTTPRequestHandler):
    def __init__(self,*args,**kw):super().__init__(*args,directory=str(ROOT/'output'),**kw)
    def end_headers(self):self.send_header('Cache-Control','no-store');super().end_headers()
    def reply(self,status,data):
        raw=json.dumps(data,ensure_ascii=False).encode()
        self.send_response(status);self.send_header('Content-Type','application/json; charset=utf-8');self.send_header('Content-Length',str(len(raw)));self.end_headers();self.wfile.write(raw)
    def do_GET(self):
        path=urlsplit(self.path).path
        if path=='/api/engine/research':
            args=parse_qs(urlsplit(self.path).query)
            result=radar_research.search(args.get('q',[''])[0][:300],args.get('axis',['all'])[0])
            value=trend_engine.snapshot()
            result['findings']=[{'id':c['id'],'title':c['title'],'horizon':{'short':'Signal récent · test rapide','long':'Historique durable · projet long à étudier','watch':'Durée non établie'}[c['lane']],'reason':c['summary'],'recommendation':c['project']['format']+' : '+c['project']['decision']} for c in value['cases'] if c['id'] in result['topics']]
            self.reply(200,result);return
        if path=='/api/engine':self.reply(200,trend_engine.snapshot());return
        if path=='/api/engine/utility':self.reply(200,utility_evidence.summary(parse_qs(urlsplit(self.path).query).get('topic',[''])[0]));return
        if self.path=='/':self.path='/app.html'
        super().do_GET()
    def do_POST(self):
        if self.headers.get('Origin') not in ORIGINS:self.reply(403,{'error':'Requête externe refusée.'});return
        if self.path=='/api/engine/refresh':self.reply(202,{'started':trend_engine.start()});return
        if self.path not in ('/api/engine/youtube','/api/engine/utility','/api/engine/track'):self.send_error(404);return
        try:
            length=int(self.headers.get('Content-Length','0'))
            if not 2<=length<=220000:raise ValueError()
            body=json.loads(self.rfile.read(length))
            if not isinstance(body,dict):raise ValueError()
            if self.path.endswith('/youtube'):value=trend_engine.configure_youtube(body.get('key'))
            elif self.path.endswith('/track'):value=trend_engine.track_candidate(body.get('id'),body.get('axis'))
            else:value=utility_evidence.import_csv(body.get('topic'),body.get('csv'))
            self.reply(200,value)
        except (ValueError,TypeError,KeyError):self.reply(400,{'error':'Données invalides. Vérifier la clé ou le format CSV anonyme.'})
        except Exception:self.reply(500,{'error':'Opération interrompue ; données précédentes conservées.'})

if __name__=='__main__':
    threading.Thread(target=trend_engine.scheduler,daemon=True).start()
    print('Radar : http://127.0.0.1:8504/app.html',flush=True)
    ThreadingHTTPServer((os.environ.get('RADAR_HOST','127.0.0.1'),8504),Handler).serve_forever()
