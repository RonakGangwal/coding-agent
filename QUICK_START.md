# Quick Start Guide - Using the Coding Agent with Another Repository

## Step 1: Set Up API Keys

First, make sure you have your API keys set as environment variables:

```bash
export ANTHROPIC_API_KEY="your_anthropic_api_key_here"
```

## Step 2: Use the Agent with Your Target Repository

### Example: Working with `/Users/rgangwal/Downloads/Codelassian/code-completion`

#### Single Query Mode

```bash
# Navigate to the coding_agent directory
cd /Users/rgangwal/Downloads/coding_agent

# Ask questions about the target repository
python main.py --repo /Users/rgangwal/Downloads/Codelassian/code-completion "What is the main purpose of this codebase?"

python main.py --repo /Users/rgangwal/Downloads/Codelassian/code-completion "Find all Python files in this repository"

python main.py --repo /Users/rgangwal/Downloads/Codelassian/code-completion "Read the README.md file"

python main.py --repo /Users/rgangwal/Downloads/Codelassian/code-completion "Search for all function definitions"

python main.py --repo /Users/rgangwal/Downloads/Codelassian/code-completion "What are the main entry points of this application?"
```

#### Interactive Mode (Recommended for Exploration)

```bash
python main.py --repo /Users/rgangwal/Downloads/Codelassian/code-completion --interactive
```

Then you can ask multiple questions:
```
🤖 Coding Agent - Interactive Mode
Enter your queries (type 'exit' or 'quit' to stop)

You: What files are in the root directory?
You: Read the main.py file
You: Find all classes defined in this codebase
You: What dependencies does this project use?
You: exit
```

## Common Use Cases for Understanding a Codebase

### 1. Get an Overview
```bash
python main.py --repo /path/to/repo "What is this project about? Read the README and main files"
```

### 2. Find Entry Points
```bash
python main.py --repo /path/to/repo "Find all files with 'if __name__ == \"__main__\"' or main functions"
```

### 3. Understand Structure
```bash
python main.py --repo /path/to/repo "List all Python files and their purposes"
```

### 4. Find Specific Patterns
```bash
python main.py --repo /path/to/repo "Find all class definitions"
python main.py --repo /path/to/repo "Find all functions that use 'requests' library"
python main.py --repo /path/to/repo "Search for TODO comments"
```

### 5. Read Specific Files
```bash
python main.py --repo /path/to/repo "Read the requirements.txt file"
python main.py --repo /path/to/repo "Read the setup.py or pyproject.toml file"
```

### 6. Understand Dependencies
```bash
python main.py --repo /path/to/repo "What external libraries does this project use?"
```

## Tips

- Use **interactive mode** (`--interactive`) when exploring a new codebase - it's more efficient
- Start with broad questions, then get more specific
- The agent can read files, so ask it to read key files like README, main files, config files
- Use search to find patterns across the codebase

## Example Session

```bash
$ cd /Users/rgangwal/Downloads/coding_agent
$ python main.py --repo /Users/rgangwal/Downloads/Codelassian/code-completion --interactive

🤖 Coding Agent - Interactive Mode
Enter your queries (type 'exit' or 'quit' to stop)

You: What is this project about?
[Agent responds with overview]

You: What files are in the root directory?
[Agent lists files]

You: Read the README.md
[Agent shows README content]

You: Find all Python files
[Agent lists Python files]

You: What is the main entry point?
[Agent identifies main files]

You: exit
```

## Alternative: Set Default Repository

You can also edit `repo_config.yaml` to set a default repository:

```yaml
repo_path: "/Users/rgangwal/Downloads/Codelassian/code-completion"
```

Then you can run without `--repo`:
```bash
python main.py "Find all Python files"
```

