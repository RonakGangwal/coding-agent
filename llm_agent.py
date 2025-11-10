# file: llm_agent.py
from openai import OpenAI
import json
import os
import logging
from tools import search_tool, read_tool, edit_tool, git_tool
from tools.utils import set_repo_path, setup_logging

# Setup logging
logger = setup_logging()

def _get_openai_client():
    """Get OpenAI/OpenRouter client with API key from environment."""
    api_key = os.getenv("OPENROUTER_API_KEY") or os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise ValueError("OPENROUTER_API_KEY or OPENAI_API_KEY environment variable not set")
    
    base_url = os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1")
    return OpenAI(base_url=base_url, api_key=api_key)


# ✅ Local function tools mapping
TOOLS = {
    "search_code": search_tool.search_code,
    "read_file": read_tool.read_file,
    "apply_edit": edit_tool.apply_edit,
    "git_commit": git_tool.git_commit,
}


def run_agent_openai(user_input: str, history: list = [], repo_path: str = None):
    """
    Run an iterative loop: user prompt -> model decides to call tools -> executes -> loops.
    
    Args:
        user_input: The user's query or instruction
        history: Previous conversation history
        repo_path: Path to the target repository (optional, uses config if not provided)
    """
    logger.info("=" * 60)
    logger.info("🚀 Starting OpenAI agent")
    logger.info(f"📝 User input: {user_input[:100]}...")
    
    # Set repo path if provided
    if repo_path:
        logger.info(f"📁 Setting repository path: {repo_path}")
        set_repo_path(repo_path)
    
    client = _get_openai_client()
    logger.debug("OpenAI client initialized")
    
    messages = [
        {"role": "system", "content": "You are a coding assistant with access to a local codebase via tools."},
        *history,
        {"role": "user", "content": user_input},
    ]

    iteration = 0
    while True:
        iteration += 1
        logger.info(f"\n--- Iteration {iteration} ---")
        logger.debug(f"Sending request to OpenAI API (model: openai/gpt-oss-20b:free)")
        response = client.chat.completions.create(
            model="openai/gpt-oss-20b:free",  # ✅ OpenRouter model
            messages=messages,
            tools=[
                {
                    "type": "function",
                    "function": {
                        "name": "search_code",
                        "description": "Search for keywords or patterns in the codebase",
                        "parameters": {
                            "type": "object",
                            "properties": {"query": {"type": "string"}},
                            "required": ["query"],
                        },
                    },
                },
                {
                    "type": "function",
                    "function": {
                        "name": "read_file",
                        "description": "Reads content of a file by path",
                        "parameters": {
                            "type": "object",
                            "properties": {"path": {"type": "string"}},
                            "required": ["path"],
                        },
                    },
                },
                {
                    "type": "function",
                    "function": {
                        "name": "apply_edit",
                        "description": "Edits a file based on instructions",
                        "parameters": {
                            "type": "object",
                            "properties": {
                                "path": {"type": "string"},
                                "instruction": {"type": "string"},
                            },
                            "required": ["path", "instruction"],
                        },
                    },
                },
                {
                    "type": "function",
                    "function": {
                        "name": "git_commit",
                        "description": "Commits changes to the repo with a message",
                        "parameters": {
                            "type": "object",
                            "properties": {"message": {"type": "string"}},
                            "required": ["message"],
                        },
                    },
                },
            ],
        )

        msg = response.choices[0].message

        # ✅ Handle tool call (if model requests one)
        if hasattr(msg, "tool_calls") and msg.tool_calls:
            tool_call = msg.tool_calls[0]
            fn_name = tool_call.function.name
            args = json.loads(tool_call.function.arguments)
            
            logger.info(f"🔧 Tool call requested: {fn_name}")
            logger.debug(f"Tool arguments: {args}")
            
            print(f"\n🔧 Agent is calling: {fn_name}({args})")
            result = TOOLS[fn_name](**args)
            logger.info(f"✅ Tool {fn_name} completed")
            logger.debug(f"Tool result: {str(result)[:200]}...")

            messages.append(msg)
            messages.append({
                "role": "tool",
                "name": fn_name,
                "content": str(result),
            })
            logger.debug("Added tool result to conversation history")

        else:
            logger.info("💬 Agent response (no tool calls)")
            print(msg.content)
            break

def run_agent_anthropic(user_input: str, history: list = [], repo_path: str = None):
    """
    Run Claude coding agent with tool calling loop
    
    Args:
        user_input: The user's query or instruction
        history: Previous conversation history
        repo_path: Path to the target repository (optional, uses config if not provided)
    """
    from anthropic import Anthropic
    
    logger.info("=" * 60)
    logger.info("🚀 Starting Anthropic (Claude) agent")
    logger.info(f"📝 User input: {user_input[:100]}...")
    
    # Set repo path if provided
    if repo_path:
        logger.info(f"📁 Setting repository path: {repo_path}")
        set_repo_path(repo_path)
    
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        logger.error("ANTHROPIC_API_KEY environment variable not set")
        raise ValueError("ANTHROPIC_API_KEY environment variable not set")
    
    logger.debug("Initializing Anthropic client")
    client = Anthropic(api_key=api_key)
    
    tools = [
        {
            "name": "search_code",
            "description": "Searches for keywords or patterns in the codebase.",
            "input_schema": {
                "type": "object",
                "properties": {"query": {"type": "string"}},
                "required": ["query"],
            },
        },
        {
            "name": "read_file",
            "description": "Reads a file by path.",
            "input_schema": {
                "type": "object",
                "properties": {"path": {"type": "string"}},
                "required": ["path"],
            },
        },
        {
            "name": "apply_edit",
            "description": "Edits a file based on given instructions.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "path": {"type": "string"},
                    "instruction": {"type": "string"},
                },
                "required": ["path", "instruction"],
            },
        },
        {
            "name": "git_commit",
            "description": "Commits code changes with a message.",
            "input_schema": {
                "type": "object",
                "properties": {"message": {"type": "string"}},
                "required": ["message"],
            },
        },
    ]
    
    messages = [*history, {"role": "user", "content": user_input}]

    iteration = 0
    while True:
        iteration += 1
        logger.info(f"\n--- Iteration {iteration} ---")
        logger.debug(f"Sending request to Anthropic API (model: claude-3-5-haiku-latest)")
        
        response = client.messages.create(
            model="claude-3-5-haiku-latest",
            max_tokens=4000,
            temperature=0.0,
            system="You are a coding assistant with access to local tools. Use the tools to help users with their coding tasks.",
            messages=messages,
            tools=tools,
        )
        
        logger.debug(f"Received response from API (response ID: {response.id})")
        
        # Collect all tool uses and text responses
        tool_uses = []
        text_responses = []
        
        for content_block in response.content:
            if content_block.type == "tool_use":
                tool_uses.append(content_block)
                logger.debug(f"Tool use detected: {content_block.name}")
            elif content_block.type == "text":
                text_responses.append(content_block.text)
                logger.debug(f"Text response received ({len(content_block.text)} chars)")
        
        # If there are text responses, print them
        if text_responses:
            logger.info("💬 Agent response (no tool calls)")
            print("\n💬 Claude:")
            for text in text_responses:
                print(text)
        
        # If there are tool uses, execute them
        if tool_uses:
            logger.info(f"🔧 Agent requested {len(tool_uses)} tool call(s)")
            
            # Prepare assistant message with all tool uses
            assistant_content = [{"type": "tool_use", "id": tu.id, "name": tu.name, "input": tu.input} for tu in tool_uses]
            messages.append({
                "role": "assistant",
                "content": assistant_content,
            })
            logger.debug("Added assistant tool use message to conversation")
            
            # Execute all tools and collect results
            tool_results = []
            for tool_use in tool_uses:
                tool_name = tool_use.name
                args = tool_use.input
                
                logger.info(f"🔧 Executing tool: {tool_name}")
                logger.debug(f"Tool arguments: {args}")
                print(f"\n🧠 Claude requested: {tool_name}({args})")

                # Run the tool and send result back
                if tool_name not in TOOLS:
                    tool_result = f"❌ Unknown tool: {tool_name}"
                    logger.error(f"Unknown tool requested: {tool_name}")
                else:
                    try:
                        tool_result = TOOLS[tool_name](**args)
                        logger.info(f"✅ Tool {tool_name} completed successfully")
                        logger.debug(f"Tool result preview: {str(tool_result)[:200]}...")
                        print(f"✅ Tool result: {tool_result}")
                    except Exception as e:
                        tool_result = f"⚠️ Tool execution failed: {e}"
                        logger.error(f"❌ Tool {tool_name} failed: {str(e)}", exc_info=True)
                        print(f"❌ {tool_result}")

                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": tool_use.id,
                    "content": str(tool_result),
                })
            
            # Append tool results as user message
            messages.append({
                "role": "user",
                "content": tool_results,
            })
            logger.debug("Added tool results to conversation, continuing loop...")
            
            # Continue loop to process tool results
            continue
        else:
            # No tool uses, we're done
            logger.info("✅ Agent completed (no more tool calls)")
            break
    
    logger.info("=" * 60)


# Alias for main.py compatibility
def run_agent(user_input: str, history: list = [], repo_path: str = None):
    """Main entry point for the coding agent
    
    Args:
        user_input: The user's query or instruction
        history: Previous conversation history (optional)
        repo_path: Path to the target repository (optional, uses config if not provided)
    """
    return run_agent_anthropic(user_input, history, repo_path)


if __name__ == "__main__":
    import sys
    logger.info("Starting coding agent from command line")
    repo_path = sys.argv[1] if len(sys.argv) > 1 else None
    query = sys.argv[2] if len(sys.argv) > 2 else "Search for 'def ' in the repo and tell me what files contain functions"
    if repo_path:
        logger.info(f"Repository path from command line: {repo_path}")
    run_agent_anthropic(query, repo_path=repo_path)
