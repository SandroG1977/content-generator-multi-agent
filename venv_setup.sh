#!/usr/bin/env bash
set -euo pipefail

python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt

echo "Virtualenv creado en .venv y dependencias instaladas (siempre que el paquete exista en PyPI)."

echo "Activa el entorno con: source .venv/bin/activate"