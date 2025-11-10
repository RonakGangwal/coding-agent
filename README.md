# Personal Coding Agent

A customizable coding agent that helps you interact with any codebase using various tools for searching, reading, editing, and git operations. Works with any repository you specify!

## Features

- **Code Search**: Search for patterns and keywords across the codebase
- **File Reading**: Read files from the repository
- **File Editing**: Apply edits using AI-powered code generation
- **Git Operations**: Create commits and manage git operations
- **Multi-Repository Support**: Use with any repository via command-line or config
- **Multiple LLM Providers**: Supports Anthropic Claude and OpenAI/OpenRouter models

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Set up API keys as environment variables:
```bash
# Required for default agent (uses Anthropic)
export ANTHROPIC_API_KEY="your_anthropic_api_key_here"

# Optional: For OpenAI/OpenRouter models
export OPENROUTER_API_KEY="your_openrouter_api_key_here"
# OR
export OPENAI_API_KEY="your_openai_api_key_here"
```

Alternatively, you can create a `.env` file (you'll need `python-dotenv` package):
```bash
ANTHROPIC_API_KEY=your_key_here
OPENROUTER_API_KEY=your_key_here
```

## Usage

### Using with a Specific Repository

The easiest way is to specify the repository path directly:

```bash
# Single query
python main.py --repo /path/to/your/repo "Find all Python files with 'def main'"

# Interactive mode (multiple queries)
python main.py --repo /path/to/your/repo --interactive
```

### Using with Current Directory

If you don't specify `--repo`, the agent will:
1. Use the current working directory, OR
2. Use the path from `repo_config.yaml` if it exists

```bash
# From within your repository
cd /path/to/your/repo
python /path/to/coding_agent/main.py "Search for TODO comments"
```

### Configuration File (Optional)

You can also configure a default repository in `repo_config.yaml`:

```yaml
# Path to the repository root (can be absolute or relative)
repo_path: "/path/to/your/repository"

# Optional: Default file extensions to search
default_file_extensions:
  - ".py"
  - ".js"
  - ".ts"
  # ... etc

# Optional: Ignore patterns (directories/files to skip)
ignore_patterns:
  - "__pycache__"
  - ".git"
  - "node_modules"
  - ".venv"
```

Then run without `--repo`:
```bash
python main.py "Find all functions"
```

### Interactive Mode

Run in interactive mode for multiple queries:
```bash
python main.py --repo /path/to/repo --interactive
```

You'll get a prompt where you can ask multiple questions:
```
🤖 Coding Agent - Interactive Mode
Enter your queries (type 'exit' or 'quit' to stop)

You: Find all Python files
You: Read the main.py file
You: exit
```

### Using the Agent Programmatically

```python
from llm_agent import run_agent

# Use with a specific repository
run_agent(
    "Find all files containing 'class' keyword",
    repo_path="/path/to/your/repo"
)

# Use with current directory or config
run_agent("Search for TODO comments")
```

## Available Tools

The agent has access to these tools:

- **`search_code`**: Search for keywords or patterns in the codebase
- **`read_file`**: Read content of a file by path
- **`apply_edit`**: Edit a file based on natural language instructions
- **`git_commit`**: Commit changes to the repository with a message

## Examples

```bash
# Search for specific patterns
python main.py --repo ~/my-project "Find all functions that use 'requests' library"

# Read a specific file
python main.py --repo ~/my-project "Read the README.md file"

# Make code changes
python main.py --repo ~/my-project "Add error handling to the main function in app.py"

# Search and analyze
python main.py --repo ~/my-project "Find all test files and tell me what they test"
```

## Project Structure

```
coding_agent/
├── main.py                  # Entry point with CLI
├── llm_agent.py             # LLM + tool calling logic
├── repo_config.yaml         # Optional config for repo path
├── requirements.txt         # Python dependencies
├── tools/
│   ├── __init__.py
│   ├── search_tool.py       # Code search functionality
│   ├── read_tool.py         # File reading
│   ├── edit_tool.py         # AI-powered file editing
│   ├── git_tool.py          # Git operations
│   └── utils.py             # Utility functions (repo path management)
└── README.md
```

## How It Works

1. **Repository Path Resolution**: The agent determines which repository to work with by:
   - Command-line `--repo` argument (highest priority)
   - `repo_config.yaml` file
   - Current working directory (fallback)

2. **Tool Execution**: All tools automatically use the configured repository path, ensuring operations happen in the correct location.

3. **Path Security**: All file operations are validated to ensure they stay within the repository root for security.

## Configuration

### Environment Variables

- `ANTHROPIC_API_KEY` (required): For Anthropic Claude models (default agent)
- `OPENROUTER_API_KEY` (optional): For OpenRouter/OpenAI models
- `OPENAI_API_KEY` (optional): Alternative to OpenRouter
- `OPENROUTER_BASE_URL` (optional): Custom OpenRouter base URL

### Config File (`repo_config.yaml`)

- `repo_path`: Default repository path
- `default_file_extensions`: File types to search (optional)
- `ignore_patterns`: Directories/files to ignore (optional)

## Tips

- Use absolute paths for `--repo` to avoid confusion
- The agent works best with git repositories (for git operations)
- Large files are truncated in read operations (first 8000 chars shown)
- Search results are limited to 10 matches for performance

## Troubleshooting

**"ANTHROPIC_API_KEY environment variable not set"**
- Make sure you've exported the environment variable or set it in your shell

**"Repository path does not exist"**
- Check that the path you provided is correct and accessible
- Use absolute paths to avoid relative path issues

**"Path is outside repository root"**
- This is a security feature. All file operations must be within the repository root
- Check that your file paths are relative to the repo root

## Future Enhancements

- Support for more LLM providers
- Vector database for better semantic search
- Advanced code analysis capabilities
- Better conversation history management
- Support for multiple file edits in one operation

