#!/usr/bin/env python3
"""Conduit'in deploy adapter'ı (deploy interface: build, deploy, seed, url, health, rollback, destroy).

Birleşik environment'ı kurar: PostgreSQL (container), conduit-api ve conduit-web (süreç). Environment, komutun
çalıştığı makinede yaşar; iş bitince kaybolur. Dışarıya tek URL verir: web'in adresi. API, web'in `/api` yolundadır.

Servis kodunun yeri `FACTORY_SOURCES` environment variable'ından okunur: {"api": "<klasör>", "web": "<klasör>"}.
Verilmezse yan yana clone'lanmış repolar kullanılır (../conduit-api, ../conduit-web).

Kullanım: adapter.py <komut> --env <preview-<id>|test> --work-item <WI-...> --commit <sha> --out <dosya>
`--commit` hub'ın commit'idir; servislerin commit'leri kaynak klasörlerinden okunur ve sonuca yazılır.
Çıkış kodu 0 ise komut başarılıdır. Sonuç --out dosyasına factory/deploy-result@1 olarak yazılır.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import secrets
import shutil
import signal
import subprocess
import sys
import time
import urllib.request
import venv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STATE = ROOT / ".factory-deploy"
POSTGRES_IMAGE = "postgres:17-alpine"


def env_kind(env: str) -> str:
    if env == "test":
        return "test"
    if re.fullmatch(r"preview-[A-Za-z0-9-]+", env):
        return "preview"
    sys.exit(f"izinli olmayan environment: {env}")  # production dahil


def ports(env: str) -> dict[str, int]:
    part = re.search(r"-p(\d)$", env)   # acceptance parçası (`acceptance.parallel`): yan yana duran preview'lar ayrı port kullanır
    base = 8100 if env == "test" else 8110 + 10 * (int(part[1]) - 1 if part else 0)
    return {"web": base, "api": base + 1, "db": base + 2}


def sources() -> dict[str, Path]:
    raw = os.environ.get("FACTORY_SOURCES")
    given = json.loads(raw) if raw else {"api": str(ROOT.parent / "conduit-api"), "web": str(ROOT.parent / "conduit-web")}
    out = {name: Path(given[name]).resolve() for name in ("api", "web")}
    for name, path in out.items():
        if not path.is_dir():
            raise RuntimeError(f"`{name}` servisinin kaynak klasörü yok: {path}")
    return out


def commit_of(path: Path) -> str:
    return subprocess.run(["git", "-C", str(path), "rev-parse", "HEAD"], check=True, capture_output=True, text=True).stdout.strip()


def state_file(env: str) -> Path:
    return STATE / f"{env}.json"


def load(env: str) -> dict:
    f = state_file(env)
    return json.loads(f.read_text()) if f.is_file() else {}


def save(env: str, data: dict) -> None:
    STATE.mkdir(exist_ok=True)
    state_file(env).write_text(json.dumps(data))


def run(cmd: list[str], cwd: Path | None = None, env: dict | None = None) -> None:
    print("$ " + " ".join(cmd), flush=True)
    subprocess.run(cmd, cwd=cwd, env={**os.environ, **(env or {})}, check=True)


def api_python() -> Path:
    return STATE / "venv-api" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")


def get(url: str) -> tuple[int, bytes]:
    with urllib.request.urlopen(url, timeout=5) as r:
        return r.status, r.read()


def wait_for(what: str, probe, seconds: int = 60) -> None:
    deadline = time.monotonic() + seconds
    while True:
        try:
            if probe():
                return
        except (OSError, ValueError):
            pass
        if time.monotonic() > deadline:
            raise RuntimeError(f"{what} {seconds} saniyede ayağa kalkmadı")
        time.sleep(0.3)


def start(env: str, name: str, cmd: list[str], cwd: Path, extra: dict) -> int:
    with open(STATE / f"{env}-{name}.log", "ab") as log:
        return subprocess.Popen(cmd, cwd=cwd, env={**os.environ, **extra}, stdout=log, stderr=log, start_new_session=True).pid


def teardown(st: dict) -> None:
    for pid in st.get("pids", {}).values():
        try:
            os.kill(pid, signal.SIGTERM)
        except OSError:
            pass
    if st.get("container"):
        subprocess.run(["docker", "rm", "-f", "-v", st["container"]], check=False, capture_output=True)


def cmd_build(a, st):
    src = sources()
    STATE.mkdir(exist_ok=True)
    if not api_python().is_file():
        venv.create(STATE / "venv-api", with_pip=True)
    run([str(api_python()), "-m", "pip", "install", "-q", "--disable-pip-version-check", "-e", str(src["api"])])
    npm = shutil.which("npm")
    if not npm:
        raise RuntimeError("npm bulunamadı")
    run([npm, "ci", "--no-audit", "--no-fund"], cwd=src["web"])
    run([npm, "run", "build"], cwd=src["web"])
    return {"artifacts": {name: f"source@{commit_of(path)}" for name, path in src.items()}}


def cmd_deploy(a, st):
    src, port = sources(), ports(a.env)
    commits = {name: commit_of(path) for name, path in src.items()}
    teardown(st)
    password, container = secrets.token_hex(16), f"conduit-{a.env.lower()}"
    subprocess.run(["docker", "rm", "-f", "-v", container], check=False, capture_output=True)
    # State her adımdan önce yazılır: deploy yarıda kalırsa destroy geride kalanı bulur.
    new = {"container": container, "pids": {}, "commit": a.commit, "commits": commits, "work_item": a.work_item}
    save(a.env, new)
    subprocess.run(["docker", "run", "-d", "--name", container, "-p", f"127.0.0.1:{port['db']}:5432", "-e", "POSTGRES_USER=conduit",
                    "-e", "POSTGRES_DB=conduit", "-e", "POSTGRES_PASSWORD", POSTGRES_IMAGE],
                   env={**os.environ, "POSTGRES_PASSWORD": password}, check=True)
    # `-h 127.0.0.1`: image'ın ilk kurulumda açtığı geçici sunucu yalnızca socket dinler, hazır sayılmaz.
    wait_for("PostgreSQL", lambda: subprocess.run(["docker", "exec", container, "pg_isready", "-q", "-h", "127.0.0.1", "-U", "conduit"],
                                                  capture_output=True).returncode == 0)
    api_env = {"DATABASE_URL": f"postgresql+psycopg://conduit:{password}@127.0.0.1:{port['db']}/conduit", "APP_COMMIT": commits["api"],
               "MAIL_TEST_MAILBOX": "1", "WEB_URL": f"http://127.0.0.1:{port['web']}"}   # gerçek mail gitmez; bu adapter yalnızca preview ve test kurar
    if env_kind(a.env) == "preview":
        api_env["PASSWORD_HASH_FAST"] = "1"   # preview test bitince silinir; `test` environment'ı ürünün gerçek hash ayarıyla çalışır
    run([str(api_python()), "-m", "alembic", "upgrade", "head"], cwd=src["api"], env=api_env)
    api_url = f"http://127.0.0.1:{port['api']}"
    new["pids"]["api"] = start(a.env, "api", [str(api_python()), "-m", "uvicorn", "conduit.main:app", "--host", "127.0.0.1", "--port", str(port["api"])], src["api"], api_env)
    save(a.env, new)
    new["pids"]["web"] = start(a.env, "web", [shutil.which("node") or "node", "node_modules/vite/bin/vite.js", "preview", "--host", "127.0.0.1",
                                              "--port", str(port["web"]), "--strictPort", "--bypass-lock"], src["web"], {"API_URL": api_url})
    save(a.env, new)
    wait_for("API", lambda: get(f"{api_url}/api/health")[0] == 200)
    wait_for("web", lambda: get(f"http://127.0.0.1:{port['web']}/")[0] == 200)
    return {"commits": commits}


def cmd_seed(a, st):
    return {}  # ürün verisi yok; ilk capability ile birlikte synthetic base data buraya eklenir


def cmd_url(a, st):
    port = ports(a.env)
    return {"url": f"http://127.0.0.1:{port['web']}", "ephemeral": True,
            "components": {"web": f"http://127.0.0.1:{port['web']}", "api": f"http://127.0.0.1:{port['api']}"}}


def cmd_health(a, st):
    web = f"http://127.0.0.1:{ports(a.env)['web']}"
    if a.commit and st["commit"] != a.commit:
        raise RuntimeError(f"environment başka bir hub commit'i için kurulu: {st['commit']} != {a.commit}")
    _, page = get(f"{web}/")
    if b'id="root"' not in page:
        raise RuntimeError("web beklenen sayfayı dönmüyor")
    body = json.loads(get(f"{web}/api/health")[1])  # web'in proxy'si üzerinden: iki bileşeni birlikte sınar
    if body.get("status") != "ok" or body.get("commit") != st["commits"]["api"]:
        raise RuntimeError(f"API sağlıksız ya da beklenen commit çalışmıyor: {body}")
    return {"healthy": True, "commits": st["commits"]}


def cmd_rollback(a, st):
    raise RuntimeError("ephemeral environment'ta önceki sürüm saklanmaz; geri alma yolu revert PR'ıdır")


def cmd_destroy(a, st):
    teardown(st)
    state_file(a.env).unlink(missing_ok=True)
    return {}


COMMANDS = {"build": cmd_build, "deploy": cmd_deploy, "seed": cmd_seed, "url": cmd_url,
            "health": cmd_health, "rollback": cmd_rollback, "destroy": cmd_destroy}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("command", choices=sorted(COMMANDS))
    ap.add_argument("--env", required=True)
    ap.add_argument("--work-item", default="")
    ap.add_argument("--commit", default="")
    ap.add_argument("--out", default="")
    a = ap.parse_args()
    env_kind(a.env)
    result = {"schema": "factory/deploy-result@1", "command": a.command, "environment": a.env, "ok": True}
    try:
        st = load(a.env)
        if a.command in ("seed", "url", "health") and not st:
            raise RuntimeError("environment kurulu değil")
        result.update(COMMANDS[a.command](a, st) or {})
    except Exception as e:
        result.update(ok=False, reason=str(e))
    if a.out:
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out).write_text(json.dumps(result, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
