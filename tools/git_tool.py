# file: tools/git_tool.py
import subprocess
import logging
from pathlib import Path
from .utils import get_repo_path

logger = logging.getLogger(__name__)

def git_commit(message: str):
    """Commit changes in the repository."""
    logger.info(f"🔨 Git commit requested with message: '{message}'")
    repo_path = get_repo_path()
    logger.debug(f"Using repository path: {repo_path}")
    
    try:
        # Change to repo directory for git commands
        logger.info("📦 Running 'git add .'...")
        result_add = subprocess.run(
            ["git", "add", "."], 
            cwd=repo_path,
            check=True,
            capture_output=True,
            text=True
        )
        logger.info("✅ Git add completed")
        
        logger.info(f"💾 Running 'git commit -m \"{message}\"'...")
        result_commit = subprocess.run(
            ["git", "commit", "-m", message], 
            cwd=repo_path,
            check=True,
            capture_output=True,
            text=True
        )
        logger.info(f"✅ Git commit successful: {message}")
        if result_commit.stdout:
            logger.debug(f"Git output: {result_commit.stdout}")
        return f"Committed successfully: {message}"
    except subprocess.CalledProcessError as e:
        logger.error(f"❌ Git commit failed: {e.stderr or e.stdout}")
        return f"Git commit failed: {e.stderr or e.stdout}"
    except Exception as e:
        logger.error(f"❌ Error during git commit: {str(e)}", exc_info=True)
        return f"Error: {str(e)}"
