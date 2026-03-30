from flask import Flask
from pathlib import Path
import sys

from app.api import api
from app.config import PORT, PLANILHA_PATH
from app.logger import setup_logger

logger = setup_logger("robot-a-server")

app = Flask(__name__)
app.register_blueprint(api)


def validar_ambiente():
    """
    Valida pré-requisitos críticos antes de subir o servidor.
    """

    # 🔴 valida planilha
    if not Path(PLANILHA_PATH).exists():
        logger.error("❌ Planilha não encontrada!")
        logger.error(f"Caminho esperado: {PLANILHA_PATH}")
        logger.error("👉 Coloque a planilha no diretório correto antes de iniciar.")
        sys.exit(1)

    logger.info(f"✅ Planilha encontrada: {PLANILHA_PATH}")


if __name__ == "__main__":
    logger.info("🔍 Validando ambiente...")

    validar_ambiente()

    logger.info(f"🚀 Robô A iniciando na porta {PORT}")
    app.run(host="0.0.0.0", port=PORT, debug=False)
