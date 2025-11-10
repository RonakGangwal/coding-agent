# file: tools/read_tool.py
import logging
from pathlib import Path
from .utils import get_repo_path, validate_path

logger = logging.getLogger(__name__)

def read_file(path: str):
    """Read a file from the repository."""
    logger.info(f"📖 Reading file: {path}")
    repo_path = get_repo_path()
    try:
        full_path = validate_path(path, repo_path)
        logger.debug(f"Resolved path: {full_path}")
        
        if not full_path.exists():
            logger.warning(f"File not found: {full_path}")
            return f"File not found: {path}"
        if not full_path.is_file():
            logger.warning(f"Path is not a file: {full_path}")
            return f"Path is not a file: {path}"
        
        text = full_path.read_text(encoding="utf-8")
        file_size = len(text)
        logger.info(f"✅ Read file successfully: {file_size} characters")
        
        # Truncate for safety but show more content
        if file_size > 8000:
            logger.info(f"⚠️  File truncated (showing first 8000 of {file_size} characters)")
            return text[:8000] + f"\n\n... (truncated, file is {file_size} characters total)"
        return text
    except Exception as e:
        logger.error(f"❌ Error reading file {path}: {str(e)}")
        return f"Error reading file {path}: {str(e)}"
