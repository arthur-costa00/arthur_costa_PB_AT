"""Serve a interface e encaminha chamadas para os dois agentes locais."""

import argparse
import json
import os
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent
ORIGINS = {
    "planejador": os.getenv("TP5_AGENT1_URL", "http://127.0.0.1:8001").rstrip("/"),
    "corretor": os.getenv("TP5_AGENT2_URL", "http://127.0.0.1:8002").rstrip("/"),
}
ROUTE = re.compile(r"/api/(planejador|corretor)(/run|/status/[a-f0-9]{32})")
ASSETS = {
    "/": ("index.html", "text/html"),
    "/app.js": ("app.js", "text/javascript"),
    "/style.css": ("style.css", "text/css"),
}


class Interface(BaseHTTPRequestHandler):
    def send_content(self, status, body, content_type="application/json"):
        self.send_response(status)
        self.send_header("Content-Type", f"{content_type}; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(body)

    def send_json(self, status, data):
        self.send_content(status, json.dumps(data, ensure_ascii=False).encode())

    def handle_request(self):
        port = self.server.server_port
        hosts = {f"127.0.0.1:{port}", f"localhost:{port}"}
        if self.headers.get("Host") not in hosts:
            self.send_json(403, {"detail": "Abra a interface pelo endereço local."})
            return

        if self.command == "GET" and self.path in ASSETS:
            file, content_type = ASSETS[self.path]
            self.send_content(200, (ROOT / file).read_bytes(), content_type)
            return
        if self.command == "GET" and self.path == "/api/exercicios":
            rubricas = ROOT.parent / "agent2/data/rubricas.json"
            data = json.loads(rubricas.read_text(encoding="utf-8"))
            self.send_json(200, [
                {"id": item["id"], "enunciado": item["enunciado"]} for item in data
            ])
            return

        route = ROUTE.fullmatch(self.path)
        if not route:
            self.send_json(404, {"detail": "Rota não encontrada."})
            return
        agent, path = route.groups()
        expected = "POST" if path == "/run" else "GET"
        if expected != self.command:
            self.send_json(405, {"detail": "Método não permitido."})
            return
        body = None
        if expected == "POST":
            if self.headers.get("Origin", f"http://{self.headers['Host']}") != f"http://{self.headers['Host']}":
                self.send_json(403, {"detail": "Origem não permitida."})
                return
            if self.headers.get_content_type() != "application/json":
                self.send_json(415, {"detail": "Envie a solicitação em JSON."})
                return
            length = self.headers.get("Content-Length", "")
            if not length.isdecimal() or not 0 < int(length) <= 65536:
                self.send_json(413, {"detail": "Tamanho da solicitação inválido."})
                return
            body = self.rfile.read(int(length))

        request = Request(
            ORIGINS[agent] + path, data=body, method=expected,
            headers={"Accept": "application/json", "Content-Type": "application/json"},
        )
        try:
            with urlopen(request, timeout=8) as response:
                self.send_content(response.status, response.read())
        except HTTPError as exc:
            with exc:
                if exc.headers.get_content_type() == "application/json":
                    self.send_content(exc.code, exc.read())
                else:
                    self.send_json(502, {"detail": "O agente retornou um erro de comunicação."})
        except (URLError, TimeoutError):
            self.send_json(503, {"detail": f"Serviço indisponível. Confira se o {agent} está rodando."})

    do_GET = handle_request
    do_POST = handle_request


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8080)
    args = parser.parse_args()
    with ThreadingHTTPServer(("127.0.0.1", args.port), Interface) as server:
        print(f"Interface TP5: http://127.0.0.1:{server.server_port}", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
