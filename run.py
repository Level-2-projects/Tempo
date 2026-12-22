"""Start Tempo locally:  python run.py   (then open http://127.0.0.1:5000)

Debug mode is OFF by default. For development turn it on with:
    Windows (PowerShell):  $env:TEMPO_DEBUG="1"; python run.py
    Mac / Linux:           TEMPO_DEBUG=1 python run.py
"""

import os

from app import create_app

app = create_app()

if __name__ == "__main__":
    app.run(debug=os.environ.get("TEMPO_DEBUG") == "1")
