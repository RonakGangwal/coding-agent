# Logging Guide

The coding agent now includes comprehensive logging to help you track what it's doing at every step.

## Log Levels

The agent uses Python's standard logging levels:

- **DEBUG**: Detailed information for diagnosing problems (API calls, path resolution, etc.)
- **INFO**: General informational messages about what the agent is doing (default)
- **WARNING**: Warning messages for potential issues
- **ERROR**: Error messages for failures

## Setting Log Level

### Via Environment Variable

```bash
# Set to DEBUG for maximum detail
export LOG_LEVEL=DEBUG
python main.py --repo /path/to/repo "query"

# Set to WARNING to see only warnings and errors
export LOG_LEVEL=WARNING
python main.py --repo /path/to/repo "query"
```

### Via Command Line

```bash
# Use --log-level flag
python main.py --repo /path/to/repo --log-level DEBUG "query"
python main.py --repo /path/to/repo --log-level ERROR "query"
```

## What Gets Logged

### Agent Operations
- When the agent starts
- Which repository path is being used
- Each iteration of the tool-calling loop
- When API calls are made (DEBUG level)
- Tool calls requested by the agent
- Tool execution results
- When the agent completes

### Tool Operations

#### Search Tool (`search_code`)
- Search query and target directory
- Number of files searched
- Number of matches found
- Individual matches (DEBUG level)

#### Read Tool (`read_file`)
- File path being read
- File size
- Truncation warnings if file is large
- Errors if file not found

#### Edit Tool (`apply_edit`)
- File being edited
- Edit instruction (first 100 chars, DEBUG level)
- API call to generate edit
- File size before/after
- Diff generation
- Success/failure status

#### Git Tool (`git_commit`)
- Commit message
- Git commands being executed
- Success/failure of git operations
- Git command output (DEBUG level)

### Path Management
- Repository path resolution
- Path validation
- Security checks (paths outside repo root)

## Example Log Output

### INFO Level (Default)
```
2024-01-15 10:30:45 - tools.utils - INFO - Setting repository path to: /path/to/repo
2024-01-15 10:30:45 - llm_agent - INFO - 🚀 Starting Anthropic (Claude) agent
2024-01-15 10:30:45 - llm_agent - INFO - 📝 User input: Find all Python files...
2024-01-15 10:30:46 - llm_agent - INFO - --- Iteration 1 ---
2024-01-15 10:30:46 - llm_agent - INFO - 🔧 Agent requested 1 tool call(s)
2024-01-15 10:30:46 - tools.search_tool - INFO - 🔍 Starting code search for query: '\.py'
2024-01-15 10:30:47 - tools.search_tool - INFO - ✅ Search complete: searched 45 files, found 12 matches
2024-01-15 10:30:47 - llm_agent - INFO - ✅ Tool search_code completed successfully
```

### DEBUG Level
```
2024-01-15 10:30:45 - tools.utils - DEBUG - Using explicitly set repo path: /path/to/repo
2024-01-15 10:30:45 - llm_agent - DEBUG - Initializing Anthropic client
2024-01-15 10:30:46 - llm_agent - DEBUG - Sending request to Anthropic API (model: claude-3-5-haiku-latest)
2024-01-15 10:30:46 - llm_agent - DEBUG - Received response from API (response ID: msg_abc123)
2024-01-15 10:30:46 - llm_agent - DEBUG - Tool use detected: search_code
2024-01-15 10:30:46 - llm_agent - DEBUG - Tool arguments: {'query': '\\.py'}
2024-01-15 10:30:46 - tools.search_tool - DEBUG - Searching in directory: /path/to/repo
2024-01-15 10:30:47 - tools.search_tool - DEBUG - Match found in: src/main.py
2024-01-15 10:30:47 - llm_agent - DEBUG - Tool result preview: ['src/main.py', 'src/utils.py'...
```

## Print Statements

In addition to logging, the agent also uses print statements for important user-facing events:

- **Tool calls**: Shows when the agent is calling a tool
- **Tool results**: Shows the result of tool execution
- **Agent responses**: Shows the final response from the agent

These print statements appear in the console output alongside the agent's responses, making it easy to see what's happening in real-time.

## Tips

1. **Start with INFO level** to see the general flow
2. **Use DEBUG level** when troubleshooting issues or understanding detailed behavior
3. **Use WARNING/ERROR** to filter out informational messages and focus on problems
4. **Logs include timestamps** so you can track how long operations take
5. **All file operations are logged** for security and debugging

## Logging Format

Logs follow this format:
```
TIMESTAMP - MODULE - LEVEL - MESSAGE
```

Example:
```
2024-01-15 10:30:45 - tools.search_tool - INFO - 🔍 Starting code search for query: 'def '
```

This makes it easy to:
- See when things happened
- Identify which module logged the message
- Filter by log level
- Track the flow of operations

