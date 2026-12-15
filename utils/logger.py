"""Safe application logging for local development and serverless deployment."""
import logging
import os
import sys
from datetime import datetime
from pathlib import Path

LOG_DIR = Path("/tmp/claudex/logs") if os.environ.get("VERCEL") else Path(__file__).resolve().parent.parent / "logs"


def get_logger(name: str) -> logging.Logger:
    logger = logging.getLogger(name)
    if logger.handlers:
        return logger

    logger.setLevel(logging.INFO)
    logger.propagate = False
    fmt = logging.Formatter(
        "[%(asctime)s] %(levelname)-8s %(name)-25s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    console = logging.StreamHandler(sys.stdout)
    console.setFormatter(fmt)
    logger.addHandler(console)

    # Cloud functions have read-only code directories. Use Vercel runtime logs.
    if not os.environ.get("VERCEL"):
        try:
            LOG_DIR.mkdir(parents=True, exist_ok=True)
            logfile = LOG_DIR / f"agent_{datetime.now().strftime('%Y-%m-%d')}.log"
            handler = logging.FileHandler(logfile, encoding="utf-8")
            handler.setFormatter(fmt)
            logger.addHandler(handler)
        except OSError:
            logger.warning("File logging unavailable; continuing with stdout")
    return logger
