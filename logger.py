import logging
import os
import sys

try:
    from pythonjsonlogger import jsonlogger
    HAS_JSONLOGGER = True
except ImportError:
    HAS_JSONLOGGER = False

# Global ES connection - initialized on first use
es_client = None
es_ready = False

def get_es_connection():
    """Lazy initialization of Elasticsearch connection"""
    global es_client, es_ready
    
    if es_ready:
        return es_client
    
    try:
        from elasticsearch import Elasticsearch
        import time
        
        # Retry connection a few times
        max_retries = 3
        for attempt in range(max_retries):
            try:
                # For Elasticsearch 9.x, use simpler initialization
                es_client = Elasticsearch(
                    hosts=["http://elasticsearch:9200"],
                    request_timeout=10,
                    max_retries=3,
                    retry_on_timeout=True,
                    verify_certs=False
                )
                
                # Test connection
                info = es_client.info()
                print(f"[ES] Connected: {info['version']['number']}", flush=True)
                es_ready = True
                return es_client
            except Exception as e:
                if attempt < max_retries - 1:
                    print(f"[ES] Connection attempt {attempt + 1} failed: {e}. Retrying...", flush=True)
                    time.sleep(2)
                else:
                    raise
        
    except Exception as e:
        print(f"[ES] Connection failed after retries: {e}. Logging will continue without Elasticsearch.", flush=True)
        es_ready = False  # Allow graceful degradation
        return None

class ElasticsearchHandler(logging.Handler):
    def emit(self, record):
        try:
            es = get_es_connection()
            if es:
                doc = {
                    "@timestamp": record.created,
                    "level": record.levelname,
                    "logger": record.name,
                    "message": record.getMessage(),
                }
                es.index(index="react-agent-logs", document=doc)
        except Exception as e:
            pass  # Fail silently, file logging still works

def setup_logger():
    log_dir = "/app/logs"
    os.makedirs(log_dir, exist_ok=True)
    logger = logging.getLogger("ReActAgent")
    logger.setLevel(logging.INFO)
    logger.propagate = False

    if logger.handlers:
        logger.handlers.clear()

    formatter = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")

    # ========== FILE HANDLER ==========
    file_handler = logging.FileHandler(os.path.join(log_dir, "agent.log"))
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    # ========== CONSOLE HANDLER ==========
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    # ========== ELASTICSEARCH HANDLER (Lazy) ==========
    es_handler = ElasticsearchHandler()
    if HAS_JSONLOGGER:
        es_handler.setFormatter(jsonlogger.JsonFormatter())
    else:
        es_handler.setFormatter(formatter)
    logger.addHandler(es_handler)

    return logger





