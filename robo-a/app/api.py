from flask import Blueprint, request, jsonify
from .config import API_KEY
from .excel_store import get_next_task, complete_task
from .logger import setup_logger

api = Blueprint("api", __name__)
logger = setup_logger("robot-a-api")


def _auth(req):
    ok = req.headers.get("X-API-KEY") == API_KEY
    if not ok:
        logger.warning("Tentativa de acesso não autorizado")
    return ok


@api.route("/tasks/next", methods=["GET"])
def next_task():
    logger.info("Requisição para próxima tarefa")

    if not _auth(request):
        return jsonify({"error": "unauthorized"}), 401

    try:
        task = get_next_task()

        if not task:
            logger.info("Nenhuma tarefa pendente")
            return jsonify({"task": None})

        logger.info(f"Tarefa entregue: id={task['id']} codigo={task['codigo']}")
        return jsonify(task)

    except Exception as e:
        logger.exception("Erro ao obter próxima tarefa")
        return jsonify({"error": "internal_error"}), 500


@api.route("/tasks/<int:task_id>/complete", methods=["POST"])
def complete(task_id):
    logger.info(f"Recebida conclusão da task {task_id}")

    if not _auth(request):
        return jsonify({"error": "unauthorized"}), 401

    try:
        data = request.json or {}
        status = data.get("status", "CONCLUIDO")

        complete_task(task_id, status)

        logger.info(f"Tarefa {task_id} marcada como {status}")
        return jsonify({"ok": True})

    except Exception:
        logger.exception(f"Erro ao concluir task {task_id}")
