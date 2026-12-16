"""Gera o pacote do complemento: python build.py

Compacta a pasta addon/ em zoomChatHelper-<versão>.nvda-addon, na raiz do
repositório, com a versão lida do addon/manifest.ini.
"""
import os
import re
import zipfile

ROOT = os.path.dirname(os.path.abspath(__file__))
ADDON = os.path.join(ROOT, "addon")

manifest = open(os.path.join(ADDON, "manifest.ini"), encoding="utf-8").read()
version = re.search(r"(?m)^version = (.+)$", manifest).group(1).strip()
dest = os.path.join(ROOT, f"zoomChatHelper-{version}.nvda-addon")

with zipfile.ZipFile(dest, "w", zipfile.ZIP_DEFLATED) as z:
	for folder, _dirs, files in os.walk(ADDON):
		_dirs[:] = [d for d in _dirs if d != "__pycache__"]
		for name in sorted(files):
			path = os.path.join(folder, name)
			z.write(path, os.path.relpath(path, ADDON).replace(os.sep, "/"))
print("pacote gerado:", dest)
