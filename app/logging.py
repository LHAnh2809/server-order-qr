#log config (stuctlog/loguru optional)
# app/logging.py
import logging
import sys

def setup_logging():
    """
    Setup logging cơ bản cho toàn app.
    Sau này có thể thay bằng loguru / structlog.
    """
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        handlers=[logging.StreamHandler(sys.stdout)],
    )
