"""
Generador de licencias — herramienta independiente
Uso: python tools/generar_licencia.py --expire 2026-10-10 --machine ABC123

El --machine lo obtiene el cliente desde el diálogo Licencias.
"""
import argparse
import hmac
import hashlib
import base64

SECRET = b"SanCristobalLic2026"

SECRETS = {
    "San Cristobal": SECRET,
}

def generar(expire_date: str, machine_id: str, secret: bytes = SECRET) -> str:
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

