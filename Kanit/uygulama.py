from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import sys, json, webbrowser
sys.path.insert(0,str(Path(__file__).resolve().parent))
from kanit import evaluate_claim
class Handler(BaseHTTPRequestHandler):
    def send(self,data,kind):
        self.send_response(200)
        self.send_header("Content-Type",kind+"; charset=utf-8")
        self.send_header("Content-Length",str(len(data)))
        self.end_headers()
        self.wfile.write(data)
    def do_GET(self):
        if self.path!="/": return self.send_error(404)
        self.send(Path(__file__).with_name("index.html").read_bytes(),"text/html")
    def do_POST(self):
        if self.path!="/check" or self.headers.get("Origin")!=url or self.headers.get("Content-Type")!="application/json":
            return self.send_error(403)
        try:
            size=int(self.headers.get("Content-Length","0"))
            if not 0<size<8192: raise ValueError()
            args=json.loads(self.rfile.read(size))
            result=evaluate_claim(str(args["q"]),args.get("online") is True)
        except (KeyError,TypeError,ValueError,AttributeError):
            result={"error":"5–400 karakterlik tek bir iddia gir."}
        self.send(json.dumps(result).encode(),"application/json")
with ThreadingHTTPServer(("127.0.0.1",0),Handler) as server:
    url="http://127.0.0.1:"+str(server.server_port)
    print(url,flush=True)
    if "--test" not in sys.argv: webbrowser.open(url)
    server.serve_forever()
