"""
AppLogger package initializer
"""

from .app_logger import AppLogger as _AppLogger

# Expose a global structlog-style logger used across the codebase
GLOBAL_LOGGER = _AppLogger().get_logger(__name__)