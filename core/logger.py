"""Logging configuration for OmniControl."""

import sys
from pathlib import Path
from datetime import datetime
from loguru import logger

from config.settings import config


def setup_logging(log_dir: Path | None = None) -> logger:
    """Configure structured logging with file and console handlers."""
    log_dir = log_dir or config.log_dir
    log_dir.mkdir(parents=True, exist_ok=True)
    
    # Remove default handler
    logger.remove()
    
    # Console handler - colored, readable
    logger.add(
        sys.stderr,
        level="INFO",
        format=(
            "<green>{time:HH:mm:ss}</green> | "
            "<level>{level: <8}</level> | "
            "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> | "
            "<level>{message}</level>"
        ),
        colorize=True,
    )
    
    # Main log file - rotating
    logger.add(
        log_dir / "omnicontrol_{time:YYYY-MM-DD}.log",
        level="DEBUG",
        format="{time:YYYY-MM-DD HH:mm:ss.SSS} | {level: <8} | {name}:{function}:{line} | {message}",
        rotation="1 day",
        retention="30 days",
        compression="zip",
        encoding="utf-8",
    )
    
    # Actions log - separate file for audit trail
    logger.add(
        log_dir / "actions_{time:YYYY-MM-DD}.log",
        level="INFO",
        format="{time:YYYY-MM-DD HH:mm:ss.SSS} | {message}",
        rotation="1 day",
        retention="90 days",
        encoding="utf-8",
    )
    
    # Error log - errors only
    logger.add(
        log_dir / "errors_{time:YYYY-MM-DD}.log",
        level="ERROR",
        format="{time:YYYY-MM-DD HH:mm:ss.SSS} | {level: <8} | {name}:{function}:{line} | {message}",
        rotation="1 day",
        retention="90 days",
        encoding="utf-8",
    )
    
    logger.info("Logging initialized. Log directory: {}", log_dir)
    return logger


def get_logger():
    """Get the configured logger instance."""
    return logger


# Initialize on import
setup_logging()
