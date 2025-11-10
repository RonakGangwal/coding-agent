# file: tools/search_tool.py
import os, re
import logging
from pathlib import Path
from .utils import get_repo_path

logger = logging.getLogger(__name__)

def search_code(query: str, root: str = None):
    """Search for code patterns in the repository."""
    logger.info(f"🔍 Starting code search for query: '{query}'")
    if root is None:
        root = str(get_repo_path())
    
    root_path = Path(root).resolve()
    logger.debug(f"Searching in directory: {root_path}")
    matches = []
    
    # Get ignore patterns from config if available
    ignore_patterns = [".git", "__pycache__", "node_modules", ".venv", "venv"]
    try:
        import yaml
        config_file = Path("repo_config.yaml")
        if config_file.exists():
            with open(config_file, 'r') as f:
                config = yaml.safe_load(f)
                ignore_patterns = config.get('ignore_patterns', ignore_patterns)
    except Exception:
        pass
    
    files_searched = 0
    for dirpath, dirnames, filenames in os.walk(root_path):
        # Skip ignored directories
        dirnames[:] = [d for d in dirnames if not any(ignore in d for ignore in ignore_patterns)]
        
        for f in filenames:
            if f.endswith((".py", ".js", ".ts", ".java", ".jsx", ".tsx", ".cpp", ".c", ".go", ".rs", ".rb", ".php")):
                path = Path(dirpath) / f
                files_searched += 1
                try:
                    # Make path relative to repo root for cleaner output
                    rel_path = path.relative_to(root_path)
                    with open(path, "r", encoding="utf-8") as fp:
                        content = fp.read()
                        if re.search(query, content):
                            matches.append(str(rel_path))
                            logger.debug(f"Match found in: {rel_path}")
                except Exception as e:
                    logger.debug(f"Error reading {path}: {e}")
                    continue
    
    logger.info(f"✅ Search complete: searched {files_searched} files, found {len(matches)} matches")
    result = matches[:10]
    if len(matches) > 10:
        logger.info(f"⚠️  Limited results to 10 (found {len(matches)} total matches)")
    return result
