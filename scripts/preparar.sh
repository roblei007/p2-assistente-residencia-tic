#!/usr/bin/env sh
# Prepara o ambiente no Linux/macOS. Uso: sh scripts/preparar.sh
set -e
cd "$(dirname "$0")/.."
[ -x .venv/bin/python ] || python3 -m venv .venv
.venv/bin/python -m pip install --quiet -r requirements.txt
[ -f .env ] || { cp .env.example .env; echo "Criado .env: preencha GEMINI_API_KEY."; }
.venv/bin/python -m pytest -q
echo "Ative o ambiente com: . .venv/bin/activate"
