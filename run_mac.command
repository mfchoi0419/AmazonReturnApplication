
#!/bin/bash

cd "$(dirname "$0")" || exit 1

echo "Setting up Amazon Return Application..."

if ! command -v python3.12 >/dev/null 2>&1; then
    echo "Please install Python 3.12 first."
    read -p "Press Enter to exit..."
    exit 1
fi

if [ ! -d ".venv" ]; then
    python3.12 -m venv .venv || exit 1
fi

.venv/bin/python -m pip install -r requirements.txt || exit 1

echo "Launching application..."

.venv/bin/python -m streamlit run app.py
