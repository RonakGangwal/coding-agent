import argparse
import sys
import os
import logging
from llm_agent import run_agent
from tools.utils import setup_logging

# Setup logging
logger = setup_logging()


def main():
    parser = argparse.ArgumentParser(
        description="Coding Agent - AI assistant for codebases",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Use with a specific repository
  python main.py --repo /path/to/your/repo "Find all Python files"
  
  # Use with current directory (or repo_config.yaml)
  python main.py "Search for 'def ' in the repo"
  
  # Interactive mode
  python main.py --repo /path/to/your/repo --interactive
  
  # Set log level (DEBUG, INFO, WARNING, ERROR)
  LOG_LEVEL=DEBUG python main.py --repo /path/to/repo "query"
        """
    )
    
    parser.add_argument(
        "--repo",
        type=str,
        help="Path to the target repository (default: uses repo_config.yaml or current directory)"
    )
    
    parser.add_argument(
        "--interactive",
        action="store_true",
        help="Run in interactive mode (prompt for multiple queries)"
    )
    
    parser.add_argument(
        "--log-level",
        type=str,
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        help="Set logging level (default: INFO, or from LOG_LEVEL env var)"
    )
    
    parser.add_argument(
        "query",
        nargs="?",
        help="The query or instruction for the agent"
    )
    
    args = parser.parse_args()
    
    # Set log level if provided
    if args.log_level:
        os.environ["LOG_LEVEL"] = args.log_level
        # Reinitialize logging with new level
        global logger
        logger = setup_logging(args.log_level)
    
    logger.info("=" * 60)
    logger.info("🤖 Coding Agent Starting")
    logger.info("=" * 60)
    
    # Log configuration
    if args.repo:
        logger.info(f"📁 Target repository: {args.repo}")
    else:
        logger.info("📁 Using default repository (from config or current directory)")
    
    # If interactive mode, loop for queries
    if args.interactive:
        logger.info("🔄 Starting interactive mode")
        print("🤖 Coding Agent - Interactive Mode")
        print("Enter your queries (type 'exit' or 'quit' to stop)\n")
        
        history = []
        query_count = 0
        while True:
            try:
                query = input("You: ").strip()
                if not query or query.lower() in ['exit', 'quit', 'q']:
                    logger.info("User requested exit")
                    print("Goodbye!")
                    break
                
                query_count += 1
                logger.info(f"\n{'='*60}")
                logger.info(f"📝 Query #{query_count}: {query}")
                logger.info(f"{'='*60}")
                
                print()  # Blank line for readability
                run_agent(query, history=history, repo_path=args.repo)
                print()  # Blank line after response
                
                # Note: history management could be improved to track full conversation
                # For now, we'll keep it simple
                
            except KeyboardInterrupt:
                logger.info("User interrupted (Ctrl+C)")
                print("\nGoodbye!")
                break
            except Exception as e:
                logger.error(f"Error in interactive mode: {str(e)}", exc_info=True)
                print(f"Error: {e}")
    else:
        # Single query mode
        if not args.query:
            parser.print_help()
            sys.exit(1)
        
        logger.info(f"📝 Processing single query: {args.query}")
        run_agent(args.query, repo_path=args.repo)
        logger.info("✅ Agent completed")


if __name__ == "__main__":
    main()