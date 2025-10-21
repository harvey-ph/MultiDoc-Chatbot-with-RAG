"""
This module is responsible for configuring and providing a structured JSON logger.
"""

import os
import logging
import structlog
from datetime import datetime

class AppLogger:
    """
    Factory Class for creating pre-configured structured JSON loggers
    to both console and a uniquely named log file, uses 'logging' library
    for handling output and 'structlog' for processing and formatting log
    entries.
    """
    def __init__(self, log_dir="logs"):
        """
        Initializes AppLogger by setting up log directory and file.

        Args:
            log_dir (str): Name of the directory where log files will be
            stored. Defaults to "logs"
        """
        # Create the full path for the log directory if it doesn't exist.
        self.log_dir = os.path.join(os.getcwd(), log_dir)
        if not os.path.exists(self.log_dir):
            os.makedirs(self.log_dir)
         
        # Generate a unique log filename with a timestamp to prevent overwrites.
        log_filename = f"{datetime.now().strftime('%Y-%m-%d_%H-%M-%S')}.log"
        self.log_filepath = os.path.join(self.log_dir, log_filename)

    def get_logger(self, name=__file__):
        """
        This method sets up the handlers for file and console output and configures
        the structlog processing pipeline to ensure all log.
          
        Args:
            name (str): The name for the logger, typically the module's filename.
            Default to the name of the current file.

        Returns:
            structlog.BoundLogger: A configured logger ready to use.
        """
        logger_name = os.path.basename(name)

        # Configure standard logging handlers to direct logs to the correct destinations (file and console).
        file_handler = logging.FileHandler(self.log_filepath)
        file_handler.setLevel(logging.INFO)
        file_handler.setFormatter(logging.Formatter("%(message)s"))

        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        console_handler.setFormatter(logging.Formatter("%(message)s"))

        # Set up the basic configuration for the root logger.
        logging.basicConfig(
            level=logging.INFO,
            format="%(message)s",
            handlers=[console_handler, file_handler]
        )

        # Configure structlog to wrap standard logger and define the processing pipeline
        # for structured JSON output.
        structlog.configure(
            processors=[
                structlog.processors.TimeStamper(fmt="%Y-%m-%d %H:%M:%S", utc=True, key="timestamp"),
                structlog.processors.add_log_level,
                structlog.processors.EventRenamer("event_message"),
                structlog.processors.JSONRenderer()
            ],
            logger_factory=structlog.stdlib.LoggerFactory(),
            # Cache the log instance for performance.
            cache_logger_on_first_use=True
        )

        return structlog.get_logger(logger_name)