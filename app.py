#!/usr/bin/env python3
"""quebra: aprenda Python errando. Janela própria via pywebview."""
import json, os, resource, secrets, signal, subprocess, sys, tempfile, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import webview

BASE = Path(__file__).parent
PORTA = 8765  # fixa: o progresso fica salvo no navegador por endereço
TOKEN = secrets.token_hex(16)  # impede que outros sites mandem código pra cá

def topicos():
    # relido a cada acesso: editou o JSON, é só dar F5
    return [json.loads(p.read_text(encoding="utf-8"))
            for p in sorted((BASE / "exercicios").glob("*.json"))]

def limites():
    resource.setrlimit(resource.RLIMIT_FSIZE, (1_000_000, 1_000_000))  # print infinito
    resource.setrlimit(resource.RLIMIT_CPU, (5, 5))

def rodar(codigo, teste):
    with tempfile.TemporaryDirectory() as d:
        Path(d, "aluno.py").write_text(codigo, encoding="utf-8")
        # o teste roda depois do código, com acesso ao que o aluno criou
        Path(d, "main.py").write_text(
            "import runpy\nns = runpy.run_path('aluno.py')\n"
            f"exec({teste!r}, ns)\n", encoding="utf-8")
        with open(Path(d, "out"), "w+b") as out, open(Path(d, "err"), "w+b") as err:
            p = subprocess.Popen([sys.executable, "-I", "-X", "utf8", "main.py"], cwd=d,
                                 stdin=subprocess.DEVNULL, stdout=out, stderr=err,
                                 preexec_fn=limites, start_new_session=True)
            try:
                p.wait(timeout=5)
                estourou = False
            except subprocess.TimeoutExpired:
                os.killpg(p.pid, signal.SIGKILL)
                p.wait()
                estourou = True
            out.seek(0); err.seek(0)
            return {"saida": out.read(5000).decode(errors="replace"),
                    "erro": err.read(20000).decode(errors="replace")[-3000:],
                    "codigo": p.returncode, "tempo": estourou}

class App(BaseHTTPRequestHandler):
    def log_message(self, *a): pass

    def enviar(self, corpo, tipo="application/json", status=200):
        self.send_response(status)
        self.send_header("Content-Type", tipo + "; charset=utf-8")
        self.end_headers()
        self.wfile.write(corpo.encode())

    def local(self):
        return self.headers.get("Host") in (f"127.0.0.1:{PORTA}", f"localhost:{PORTA}")

    def do_GET(self):
        if not self.local():
            return self.enviar("{}", status=403)
        if self.path == "/":
            html = (BASE / "index.html").read_text(encoding="utf-8")
            self.enviar(html.replace("__TOKEN__", TOKEN), "text/html")
        elif self.path == "/topicos":
            self.enviar(json.dumps(topicos()))
        else:
            self.enviar("{}", status=404)

    def do_POST(self):
        if not self.local() or self.headers.get("X-Token") != TOKEN or self.path != "/rodar":
            return self.enviar("{}", status=403)
        d = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        self.enviar(json.dumps(rodar(d["codigo"], d.get("teste", ""))))

if __name__ == "__main__":
    url = f"http://127.0.0.1:{PORTA}"
    servidor = ThreadingHTTPServer(("127.0.0.1", PORTA), App)
    # o servidor fica só por dentro, alimentando a janela
    threading.Thread(target=servidor.serve_forever, daemon=True).start()
    webview.create_window("quebra", url, width=1100, height=750, background_color="#323437")
    # private_mode=False: sem isso o progresso some ao fechar
    webview.start(private_mode=False, storage_path=str(Path.home() / ".local/share/quebra"))
