import pandas as pd
from .config import PLANILHA_PATH
from .state import lock, processing_ids
from .logger import setup_logger

logger = setup_logger("robot-a-store")


# =========================================================
# HELPERS
# =========================================================

def _normalizar_colunas(df: pd.DataFrame) -> pd.DataFrame:
    """
    Normaliza nomes das colunas para evitar:
    - espaços invisíveis
    - maiúsculas/minúsculas
    """
    df.columns = [str(c).strip().lower() for c in df.columns]
    return df


def _normalizar_status(df: pd.DataFrame) -> pd.DataFrame:
    """
    Normaliza valores da coluna status.
    """
    if "status" not in df.columns:
        raise RuntimeError(
            f"Coluna 'status' não encontrada. Colunas atuais: {list(df.columns)}"
        )

    df["status"] = (
        df["status"]
        .astype(str)
        .str.strip()
        .str.upper()
    )
    return df


# =========================================================
# IO
# =========================================================

def _load_df():
    logger.debug(f"Carregando planilha: {PLANILHA_PATH}")

    df = pd.read_excel(PLANILHA_PATH)

    # 🔥 normalizações críticas
    df = _normalizar_colunas(df)
    df = _normalizar_status(df)

    # 🔎 logs de diagnóstico (nível INFO para você ver)
    logger.info(f"📊 Total de linhas: {len(df)}")
    logger.info(f"📊 Status únicos: {df['status'].unique()}")

    return df


def _save_df(df):
    df.to_excel(PLANILHA_PATH, index=False)
    logger.debug("Planilha salva")


# =========================================================
# CORE
# =========================================================

def get_next_task():
    with lock:
        df = _load_df()

        # 🔥 filtro robusto
        pendentes = df[df["status"] == "PENDENTE"]

        logger.info(f"🔎 Pendentes encontrados: {len(pendentes)}")

        if pendentes.empty:
            logger.info("📭 Nenhuma task pendente encontrada")
            return None

        row = pendentes.iloc[0]
        task_id = int(row["id"])

        if task_id in processing_ids:
            logger.warning(f"⚠️ Task {task_id} já estava em processamento (cache)")
            return None

        # 🔄 marca como PROCESSANDO
        df.loc[df["id"] == task_id, "status"] = "PROCESSANDO"
        _save_df(df)

        processing_ids.add(task_id)

        logger.info(f"🚚 Task {task_id} movida para PROCESSANDO")

        return {
            "id": task_id,
            "codigo": row["codigo"]
        }


def complete_task(task_id: int, status: str):
    with lock:
        df = _load_df()

        logger.info(f"📥 Recebida conclusão da task {task_id} → {status}")

        df.loc[df["id"] == task_id, "status"] = str(status).strip().upper()
        _save_df(df)

        processing_ids.discard(task_id)

        logger.info(f"✅ Task {task_id} finalizada com status {status}")
