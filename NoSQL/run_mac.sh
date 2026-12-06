#!/bin/bash

set -e

cd "$(dirname "$0")"

if [ ! -d ".venv" ]; then
    python3.12 -m venv .venv
fi

source .venv/bin/activate

python -m pip install -r requirements.txt

if [ ! -f ".env" ]; then
    cp .env.example .env
    echo "Configure your database credentials in .env"
    exit 1
fi

echo "=== DATABASE CONNECTION TEST ==="
python database.py

echo "=== DATA MIGRATION ==="
python migrate.py

echo "=== DATA VALIDATION ==="
python validate.py

echo "=== QUERY VERIFICATION ==="
python verify_queries.py

echo "=== ALL OPERATIONS COMPLETED ==="