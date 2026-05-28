"""
Generador de licencias — herramienta independiente
Uso: python tools/generar_licencia.py --expire 2026-10-10 --machine ABC123

El --machine lo obtiene el cliente desde el diálogo Licencias.
"""
import argparse
import hmac
import hashlib
import base64
import json
import os

PROYECTOS_FILE = os.path.join(os.path.dirname(__file__), "proyectos.json")

_DEFAULT_SECRETS = {
    "San Cristobal": b"SanCristobalLic2026",
    "TekerBot": b"TekerBot2026",
}

def _load_secrets():
    if os.path.exists(PROYECTOS_FILE):
        with open(PROYECTOS_FILE) as f:
            raw = json.load(f)
            if raw:
                return {k: v.encode() for k, v in raw.items()}
    return _DEFAULT_SECRETS.copy()

def save_secrets(secrets):
    raw = {k: v.decode() for k, v in secrets.items()}
    with open(PROYECTOS_FILE, "w") as f:
        json.dump(raw, f, indent=2, ensure_ascii=False)

SECRETS = _load_secrets()

def generar(expire_date: str, machine_id: str, secret: bytes = b"SanCristobalLic2026") -> str:
    msg = f"{expire_date}:{machine_id}"
    sig = hmac.new(secret, msg.encode(), hashlib.sha256).hexdigest()[:16]
    return base64.b64encode(f"{msg}:{sig}".encode()).decode()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generar clave de licencia")
    parser.add_argument("--expire", required=True, help="Fecha de vencimiento (YYYY-MM-DD)")
    parser.add_argument("--machine", required=True, help="Machine ID del cliente")
    args = parser.parse_args()

    key = generar(args.expire, args.machine)
    print(f"Clave de licencia:\n{key}")

