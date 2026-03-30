import secrets
import string
import re
from pathlib import Path
from datetime import datetime


# caminho do config.py (mesma pasta do app)
CONFIG_PATH = Path(__file__).resolve().parent / "config.py"


# ------------------------------------------------------------------
# 🔐 GERAÇÃO DE TOKEN
# ------------------------------------------------------------------

def gerar_token(tamanho: int = 48) -> str:
    """Gera token criptograficamente seguro."""
    alfabeto = string.ascii_letters + string.digits
    return ''.join(secrets.choice(alfabeto) for _ in range(tamanho))


def gerar_api_key(prefixo: str = "rk") -> str:
    """Gera API Key padrão profissional."""
    token = secrets.token_urlsafe(32)
    return f"{prefixo}_{token}"


# ------------------------------------------------------------------
# 💾 ATUALIZA config.py
# ------------------------------------------------------------------

def aplicar_api_key_no_config(nova_key: str) -> Path:
    """
    Atualiza a variável API_KEY dentro do config.py.
    Cria backup automático.
    """

    if not CONFIG_PATH.exists():
        raise FileNotFoundError(f"config.py não encontrado em: {CONFIG_PATH}")

    conteudo = CONFIG_PATH.read_text(encoding="utf-8")

    # backup
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_path = CONFIG_PATH.with_suffix(f".bak_{timestamp}")
    backup_path.write_text(conteudo, encoding="utf-8")

    # substituição segura
    novo_conteudo, n = re.subn(
        r'API_KEY\s*=\s*["\'].*?["\']',
        f'API_KEY = "{nova_key}"',
        conteudo
    )

    if n == 0:
        raise RuntimeError(
            "Não encontrei a variável API_KEY no config.py.\n"
            "Garanta que exista uma linha como:\n"
            'API_KEY = "ALTERAR"'
        )

    CONFIG_PATH.write_text(novo_conteudo, encoding="utf-8")

    return backup_path


# ------------------------------------------------------------------
# 🚀 EXECUÇÃO DIRETA
# ------------------------------------------------------------------

def main():
    print("🔐 Gerando nova API Key...\n")

    nova_key = gerar_api_key()
    backup = aplicar_api_key_no_config(nova_key)

    print("✅ API Key aplicada com sucesso!\n")
    print(f"🔑 Nova chave:\n{nova_key}\n")
    print(f"💾 Backup criado em:\n{backup}\n")


if __name__ == "__main__":
    main()
