"""Un solo archivo para abrir la aplicación.

    python3 iniciar.py

Se abre la ventana; al cerrarla termina el programa. No hay que instalar nada.
"""
import os
import sys

# Evita el aviso de macOS sobre la versión de Tk (es solo un mensaje, no un error).
os.environ.setdefault("TK_SILENCE_DEPRECATION", "1")
# Permite ejecutarlo desde cualquier carpeta.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.interfaz import main  # noqa: E402

if __name__ == "__main__":
    main()
