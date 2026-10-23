import os
import sys

# Valores FALSOS solo para pruebas. Nunca uses aquí datos reales.
os.environ.setdefault("SECRET_KEY", "llave-solo-para-tests")
os.environ.setdefault("DATABASE_URL", "sqlite://")

# Permite hacer "import auth_middleware" desde la carpeta tests/
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
