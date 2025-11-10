"""Utility functions for the coding agent tools."""

import os
import logging
from pathlib import Path
from typing import Optional

# Configure logging
def setup_logging(level: str = None):
    """Setup logging configuration."""
    if level is None:
        level = os.getenv("LOG_LEVEL", "INFO").upper()
    
    log_format = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    logging.basicConfig(
        level=getattr(logging, level, logging.INFO),
        format=log_format,
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    
    return logging.getLogger(__name__)

# Initialize logger
logger = setup_logging()


# Global repo path - can be set by the agent
_REPO_PATH: Optional[Path] = None


def set_repo_path(repo_path: str) -> None:
    """Set the repository path for all tools to use."""
    global _REPO_PATH
    _REPO_PATH = Path(repo_path).expanduser().resolve()
    logger.info(f"Setting repository path to: {_REPO_PATH}")
    if not _REPO_PATH.exists():
        logger.error(f"Repository path does not exist: {repo_path}")
        raise ValueError(f"Repository path does not exist: {repo_path}")
    logger.info(f"Repository path validated: {_REPO_PATH}")


def get_repo_path(config_path: str = "repo_config.yaml") -> Path:
    """Get the repository path from global setting, config file, or default to current dir."""
    global _REPO_PATH
    
    # If repo path was explicitly set, use it
    if _REPO_PATH is not None:
        logger.debug(f"Using explicitly set repo path: {_REPO_PATH}")
        return _REPO_PATH
    
    # Try to read from config file
    try:
        import yaml
        config_file = Path(config_path)
        if config_file.exists():
            logger.debug(f"Reading repo path from config file: {config_file}")
            with open(config_file, 'r') as f:
                config = yaml.safe_load(f)
                repo_path = config.get('repo_path', '.')
                resolved_path = Path(repo_path).expanduser().resolve()
                logger.info(f"Using repo path from config: {resolved_path}")
                return resolved_path
    except Exception as e:
        logger.warning(f"Could not read config file {config_path}: {e}")
    
    # Default to current directory
    default_path = Path('.').resolve()
    logger.info(f"Using default repo path (current directory): {default_path}")
    return default_path


def validate_path(path: str, base_path: Optional[Path] = None) -> Path:
    """Validate and resolve a file path relative to base_path."""
    if base_path is None:
        base_path = get_repo_path()
    
    logger.debug(f"Validating path: {path} (base: {base_path})")
    
    # If path is already absolute, check if it's within base_path
    path_obj = Path(path)
    if path_obj.is_absolute():
        full_path = path_obj.resolve()
    else:
        full_path = (base_path / path).resolve()
    
    # Security check: ensure path is within base_path
    try:
        full_path.relative_to(base_path)
        logger.debug(f"Path validated: {full_path}")
    except ValueError:
        logger.error(f"Path {path} is outside repository root {base_path}")
        raise ValueError(f"Path {path} is outside repository root {base_path}")
    
    return full_path


def ensure_file_exists(file_path: Path) -> None:
    """Ensure a file exists, create parent directories if needed."""
    file_path.parent.mkdir(parents=True, exist_ok=True)
    if not file_path.exists():
        file_path.touch()

