# file: tools/edit_tool.py
from anthropic import Anthropic
from pathlib import Path
import difflib
import os
import logging
from .utils import get_repo_path, validate_path

logger = logging.getLogger(__name__)

def _get_anthropic_client():
    """Get Anthropic client with API key from environment."""
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        logger.error("ANTHROPIC_API_KEY environment variable not set")
        raise ValueError("ANTHROPIC_API_KEY environment variable not set")
    logger.debug("Anthropic client initialized")
    return Anthropic(api_key=api_key)

def apply_edit(path: str, instruction: str):
    """Apply an edit instruction to a file in the repository."""
    logger.info(f"✏️  Applying edit to file: {path}")
    logger.debug(f"Edit instruction: {instruction[:100]}...")
    repo_path = get_repo_path()
    try:
        full_path = validate_path(path, repo_path)
        logger.debug(f"Resolved edit path: {full_path}")
        
        # Read existing file or create new one
        if full_path.exists():
            old = full_path.read_text(encoding="utf-8")
            logger.info(f"📄 Reading existing file ({len(old)} characters)")
        else:
            old = ""
            logger.info(f"📝 Creating new file: {full_path}")
            # Create parent directories if needed
            full_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Use Anthropic to generate the edit
        logger.info("🤖 Calling Anthropic API to generate edit...")
        client = _get_anthropic_client()
        prompt = f"Apply the following instruction to the code:\n{instruction}\n\nCode:\n{old}\nReturn full updated file content."
        response = client.messages.create(
            model="claude-3-5-haiku-latest",
            max_tokens=4000,
            messages=[{"role": "user", "content": prompt}]
        )
        new = response.content[0].text
        logger.info(f"✅ Received edited content from API ({len(new)} characters)")
        
        # Write the updated content
        logger.info(f"💾 Writing changes to file: {full_path}")
        full_path.write_text(new, encoding="utf-8")
        
        # Generate diff
        if old:
            diff = "".join(difflib.unified_diff(
                old.splitlines(1), 
                new.splitlines(1), 
                fromfile=str(full_path.relative_to(repo_path)), 
                tofile=str(full_path.relative_to(repo_path))
            ))
            logger.info(f"📊 Generated diff ({len(diff)} characters)")
        else:
            diff = f"New file created: {full_path.relative_to(repo_path)}\n"
            logger.info("📝 New file created")
        
        result = {"patch": diff[:2000], "file": str(full_path.relative_to(repo_path))}
        logger.info(f"✅ Edit applied successfully to: {result['file']}")
        return result
    except Exception as e:
        logger.error(f"❌ Failed to apply edit: {str(e)}", exc_info=True)
        return {"error": f"Failed to apply edit: {str(e)}"}
