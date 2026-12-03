"""One-command local launch, Python standard library only."""
import threading
import webbrowser
from http.server import ThreadingHTTPServer
from server import Handler
from trend_engine import scheduler

if __name__=='__main__':
    try:server=ThreadingHTTPServer(('127.0.0.1',8504),Handler)
    except OSError:
        print('Le port 8504 est occupé. Si le radar tourne déjà, ouvrir http://127.0.0.1:8504/app.html')
        raise SystemExit(1)
    threading.Thread(target=scheduler,daemon=True).start()
    webbrowser.open('http://127.0.0.1:8504/app.html')
    print('Radar ouvert : http://127.0.0.1:8504/app.html — Ctrl+C pour arrêter.')
    try:server.serve_forever()
    except KeyboardInterrupt:server.server_close()
