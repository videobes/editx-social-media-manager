"""Set the outbound SMTP password from an interactive root terminal."""
import base64
import getpass
import os
from pathlib import Path
import subprocess
import sys
import tempfile

root = Path("/opt/videobes")
target = root / "config/editx.env"
settings = {
    "EDITX_SMTP_HOST": "email-ssl.com.br",
    "EDITX_SMTP_PORT": "465",
    "EDITX_SMTP_USER": "enviopainel@videobes.com.br",
    "EDITX_SMTP_FROM": "enviopainel@videobes.com.br",
}
if os.geteuid() != 0 or not sys.stdin.isatty():
    raise SystemExit("Execute como root em uma sessão SSH interativa.")
password = getpass.getpass("Senha SMTP de enviopainel@videobes.com.br: ")
if not password or password != getpass.getpass("Confirme a senha SMTP: "):
    raise SystemExit("Senha vazia ou confirmação diferente. Configuração preservada.")
settings["EDITX_SMTP_PASSWORD_B64"] = base64.b64encode(password.encode()).decode()
managed = {*settings, "EDITX_SMTP_PASSWORD"}
lines = [line for line in target.read_text().splitlines() if line.partition("=")[0].strip() not in managed]
lines.extend(f"{name}={value}" for name, value in settings.items())
with tempfile.NamedTemporaryFile(mode="w", dir=target.parent, delete=False) as temporary:
    temporary.write("\n".join(lines) + "\n")
    temporary.flush()
    os.fsync(temporary.fileno())
os.replace(temporary.name, target)
subprocess.run(["docker", "compose", "up", "-d", "--wait"], cwd=root / "editx", check=True)
print("Configuração aplicada. Cadastro público permanece fechado.")
