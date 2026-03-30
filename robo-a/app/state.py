from threading import Lock

lock = Lock()

# cache simples em memória
processing_ids = set()