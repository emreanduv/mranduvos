"""Bilig'in motoru (llama.cpp llama-server): yalnız bu kullanıcı için açar, konuşur, kapatır. GTK'ya bağlı değildir.

Sunucu yalnız 127.0.0.1'de, rastgele boş bir kapıda ve her açılışta yeni bir gizli anahtarla çalışır;
aynı bilgisayardaki başka bir kullanıcı ya da program anahtarı bilmeden konuşmaya erişemez. Anahtar süreç
listesinde görünmesin diye komut satırına değil ortam değişkenine (LLAMA_API_KEY) yazılır. Pencere ya da oturum
beklenmedik kapanırsa motor da kapanır (setpriv --pdeathsig), bellekte kalmaz.
"""
import json
import os
import secrets
import shutil
import signal
import socket
import subprocess
import urllib.error
import urllib.request

GUNLUK = os.path.join(os.environ.get("XDG_CACHE_HOME") or os.path.join(os.path.expanduser("~"), ".cache"),
                      "mranduvos", "bilig.log")


class Motor:
    """llama-server'ı yalnız bu kullanıcı için açar ve kapatır."""

    def __init__(self, bilgi, gpu):
        self.bilgi, self.gpu = bilgi, gpu
        self.surec = None
        self.kapi = 0
        self.anahtar = secrets.token_urlsafe(24)

    def baslat(self):
        with socket.socket() as s:
            s.bind(("127.0.0.1", 0))
            self.kapi = s.getsockname()[1]
        motor = self.bilgi["motor"]
        komut = [os.path.join(motor, "llama-server"), "-m", self.bilgi["model_yolu"], "--host", "127.0.0.1",
                 "--port", str(self.kapi), "-c", str(self.bilgi.get("baglam", 4096)),
                 "--jinja", "--no-webui", "-a", "bilig"]
        komut += ["-ngl", "99", "-sm", "none", "-mg", "0"] if self.gpu else ["-ngl", "0", "--device", "none"]
        os.makedirs(os.path.dirname(GUNLUK), exist_ok=True)
        gunluk = open(GUNLUK, "w")
        ortam = {**os.environ, "LD_LIBRARY_PATH": motor, "LLAMA_API_KEY": self.anahtar}
        if shutil.which("setpriv"):  # bu süreç (pencere) ölünce motora TERM gider
            komut = ["setpriv", "--pdeathsig", "TERM", "--"] + komut
        self.surec = subprocess.Popen(komut, stdout=gunluk, stderr=subprocess.STDOUT, env=ortam,
                                      start_new_session=True)

    def hazir_mi(self):
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{self.kapi}/health", timeout=2) as r:
                return json.load(r).get("status") == "ok"
        except (OSError, ValueError):
            return False

    def yasiyor(self):
        return self.surec is not None and self.surec.poll() is None

    def durdur(self):
        if self.yasiyor():
            try:
                os.killpg(self.surec.pid, signal.SIGTERM)
                self.surec.wait(5)
            except (OSError, subprocess.TimeoutExpired):
                try:
                    os.killpg(self.surec.pid, signal.SIGKILL)
                except OSError:
                    pass
        self.surec = None

    def sor(self, mesajlar, her_parca, iptal):
        istek = {"messages": mesajlar, "stream": True, "max_tokens": 700, "temperature": 0.3,
                 "chat_template_kwargs": {"enable_thinking": False}}
        r = urllib.request.Request(f"http://127.0.0.1:{self.kapi}/v1/chat/completions", json.dumps(istek).encode(),
                                   {"Content-Type": "application/json", "Authorization": f"Bearer {self.anahtar}"})
        with urllib.request.urlopen(r, timeout=600) as yanit:
            for satir in yanit:
                if iptal.is_set():
                    return
                satir = satir.decode("utf-8", "replace").strip()
                if not satir.startswith("data:"):
                    continue
                veri = satir[5:].strip()
                if veri == "[DONE]":
                    return
                try:
                    parca = json.loads(veri)["choices"][0]["delta"].get("content")
                except (ValueError, KeyError, IndexError):
                    continue
                if parca:
                    her_parca(parca)
