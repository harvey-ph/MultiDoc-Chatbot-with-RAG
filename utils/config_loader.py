"""
This utility module is responsible for loading YAML configuration files.
"""

import os
import yaml
from pathlib import Path
from typing import Union, Dict, Any


def _project_root() -> Path:
    """
    This function return the absolute path to the project root directory.

    Returns:
        Path (str): The absolute path to the project root directory.
    """
    return Path(__file__).resolve().parents[1]


def load_config(config_path: Union[str, None] = None) -> Dict[str, Any]:
    """
    This function find and load a YAML configuration file into a dictionary.

    The function determines the configuration file path with the following precedance:
    1. Specified 'config_path' argument passed to the fucntion
    2. 'CONFIG_PATH' in the environment variables
    3. Default path of '<project_root>/config/config.yaml'

    Args:
        config_path (Union[str, None]): Direct path to the specific file. Default to None.
     
    Returns:
        Dict[str, Any]: The contents in YAML file as a dictionary.

    Raises:
        FileNotFoundError: If the configuration file is not found.
    """
    # First, try to get the config path from an environment variable.
    env_path = os.getenv("CONFIG_PATH")

    # If no path is provided, determine the other path to use.
    if not config_path:
        # Use the path in environment variable if it exists, otherwise use the default config file.
        config_path = env_path or str(_project_root() / "config" / "config.yaml")
     
    path = Path(config_path)
    if not path.is_absolute():
        path = _project_root() / path
     
    # Check if the file exist before attempting to open it.     
    if not path.exists():
        raise FileNotFoundError(f"Config file not found at {path}")
     
    # Open YAML file and parse it.
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f) or {}