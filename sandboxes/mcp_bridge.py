#!/usr/bin/env python3
"""MCP over stdio -> MCP over HTTP: runs one stdio server as a child and answers POST /mcp with its JSON-RPC replies.

    python mcp_bridge.py [--port 8080] -- <server command...>

One child process for the container. A request with an `id` is written to the child's stdin and waits for the line
with the same id on its stdout; a notification is written and answered 202. A batch is answered as a batch. What the
child writes on its own (logs on stderr, requests of its own) is not forwarded: only replies to what was asked.
Standard library only, so the image of the server needs nothing but Python 3.

    python mcp_bridge.py --selftest
"""
import json
import signal
import subprocess
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

MAX_BODY = 4 * 1024 * 1024
TIMEOUT = 120


class Child:
    def __init__(self, cmd):
        self.proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, bufsize=1)
        self.lock = threading.Lock()
        self.waiting = {}                     # id -> [Event, reply]
        threading.Thread(target=self.read, daemon=True).start()

    def alive(self):
        return self.proc.poll() is None

    def read(self):
        for linha in self.proc.stdout:
            try:
                m = json.loads(linha)
            except ValueError:
                continue
            if isinstance(m, dict) and "id" in m and ("result" in m or "error" in m):
                with self.lock:
                    w = self.waiting.get(json.dumps(m["id"]))
                if w:
                    w[1] = m
                    w[0].set()
        with self.lock:                       # the child ended: nobody keeps waiting
            for w in self.waiting.values():
                w[0].set()

    def send(self, m):
        with self.lock:
            self.proc.stdin.write(json.dumps(m) + "\n")
            self.proc.stdin.flush()

    def ask(self, m):
        """The reply to a request, or a JSON-RPC error when the child is gone or too slow."""
        chave = json.dumps(m["id"])
        w = [threading.Event(), None]
        with self.lock:
            self.waiting[chave] = w
        try:
            self.send(m)
            w[0].wait(TIMEOUT)
        except (OSError, ValueError):
            pass
        finally:
            with self.lock:
                self.waiting.pop(chave, None)
        return w[1] or {"jsonrpc": "2.0", "id": m["id"], "error": {"code": -32000, "message": "the MCP server did not answer"}}


def handle(child, corpo):
    """(status, body or None) for a POST body."""
    try:
        msg = json.loads(corpo.decode("utf-8"))
    except (ValueError, UnicodeDecodeError):
        return 400, json.dumps({"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "not JSON"}})
    lote = isinstance(msg, list)
    respostas = []
    for m in (msg if lote else [msg]):
        if not isinstance(m, dict) or not isinstance(m.get("method"), str):
            continue                           # a reply from the client to something the child asked: not supported, dropped
        if "id" in m:
            respostas.append(child.ask(m))
        else:
            try:
                child.send(m)
            except (OSError, ValueError):
                pass
    if not respostas:
        return 202, None
    return 200, json.dumps(respostas if lote else respostas[0])


def make_handler(child):
    class H(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def log_message(self, *a):
            pass

        def _send(self, codigo, corpo=None, tipo="application/json"):
            dados = (corpo or "").encode()
            self.send_response(codigo)
            self.send_header("Content-Type", tipo)
            self.send_header("Content-Length", str(len(dados)))
            self.send_header("Connection", "close")
            self.end_headers()
            self.wfile.write(dados)

        def do_GET(self):
            if self.path == "/healthz":
                return self._send(200 if child.alive() else 503, "ok\n" if child.alive() else "the server ended\n", "text/plain")
            self._send(405, "this bridge answers POST only\n", "text/plain")

        def do_POST(self):
            if self.path.split("?")[0] != "/mcp":
                return self._send(404, "POST /mcp\n", "text/plain")
            try:
                n = int(self.headers.get("Content-Length") or 0)
            except ValueError:
                n = -1
            if not 0 < n <= MAX_BODY:
                return self._send(413 if n > MAX_BODY else 411, "a body of known size is needed\n", "text/plain")
            codigo, corpo = handle(child, self.rfile.read(n))
            self._send(codigo, corpo)
    return H


def main(argv):
    porta = 8080
    if argv[:1] == ["--port"]:
        porta, argv = int(argv[1]), argv[2:]
    if argv[:1] == ["--"]:
        argv = argv[1:]
    if not argv:
        sys.exit("usage: mcp_bridge.py [--port N] -- <server command...>")
    child = Child(argv)
    signal.signal(signal.SIGTERM, lambda *a: (child.proc.kill(), sys.exit(0)))      # as PID 1 it would ignore the signal and be killed after 10 s
    srv = ThreadingHTTPServer(("0.0.0.0", porta), make_handler(child))
    srv.daemon_threads = True
    threading.Thread(target=lambda: (child.proc.wait(), srv.shutdown()), daemon=True).start()      # the server ending ends the container
    srv.serve_forever()
    return 1


def selftest():
    import http.client
    import time
    eco = ("import sys,json\n"
           "for l in sys.stdin:\n"
           "    m=json.loads(l)\n"
           "    if 'id' in m: print(json.dumps({'jsonrpc':'2.0','id':m['id'],'result':{'echo':m['method']}}),flush=True)\n")
    child = Child([sys.executable, "-c", eco])
    srv = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(child))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    porta = srv.server_address[1]

    def post(corpo, caminho="/mcp"):
        c = http.client.HTTPConnection("127.0.0.1", porta, timeout=10)
        c.request("POST", caminho, body=corpo, headers={"Content-Type": "application/json"})
        r = c.getresponse()
        return r.status, r.read().decode()
    s, b = post(json.dumps({"jsonrpc": "2.0", "id": 7, "method": "ping"}))
    assert s == 200 and json.loads(b) == {"jsonrpc": "2.0", "id": 7, "result": {"echo": "ping"}}, (s, b)
    s, b = post(json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"}))
    assert s == 202 and not b, (s, b)
    s, b = post(json.dumps([{"jsonrpc": "2.0", "id": "a", "method": "x"}, {"jsonrpc": "2.0", "id": 2, "method": "y"}]))
    assert s == 200 and [r["id"] for r in json.loads(b)] == ["a", 2], (s, b)
    assert post("not json")[0] == 400 and post("{}", "/other")[0] == 404
    c = http.client.HTTPConnection("127.0.0.1", porta, timeout=5)
    c.request("GET", "/healthz")
    assert c.getresponse().status == 200
    child.proc.kill()
    time.sleep(0.3)
    s, b = post(json.dumps({"jsonrpc": "2.0", "id": 9, "method": "ping"}))
    assert s == 200 and "did not answer" in b, (s, b)
    c = http.client.HTTPConnection("127.0.0.1", porta, timeout=5)
    c.request("GET", "/healthz")
    assert c.getresponse().status == 503
    srv.shutdown()
    print("selftest: ok")


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        selftest()
    else:
        sys.exit(main(sys.argv[1:]))
