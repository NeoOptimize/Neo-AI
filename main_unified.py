#!/usr/bin/env python3
"""
Neo AI Assistant v1.1.0 - Unified Entry Point
Combines official Neo-AI repository with enhanced local neo-ai features
Supports: Terminal UI, VS Code Extension, Voice Commands, 31+ Operations
"""

import os
import sys
import yaml
import argparse
import logging
from pathlib import Path

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger("NeoAI")

def load_config(config_path=None):
    """Load configuration from YAML file."""
    if config_path is None:
        script_dir = Path(__file__).parent
        config_path = script_dir / 'config' / 'config.yaml'
        
        # If config.yaml doesn't exist, use example
        if not config_path.exists():
            example_path = script_dir / 'config' / 'config.yaml.example'
            if example_path.exists():
                logger.warning(f"config.yaml not found, using example from {example_path}")
                config_path = example_path
            else:
                logger.error("No configuration file found")
                return {}
    
    try:
        with open(config_path, 'r') as f:
            config = yaml.safe_load(f) or {}
        logger.info(f"Configuration loaded from {config_path}")
        return config
    except Exception as e:
        logger.error(f"Failed to load config: {e}")
        return {}

def parse_arguments():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description='Neo AI Assistant v1.1.0 - Intelligent Linux Terminal & VS Code Assistant',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s                    # Start daemon in background
  %(prog)s --terminal         # Start terminal UI
  %(prog)s --daemon           # Start as daemon service
  %(prog)s --debug            # Enable debug logging
  %(prog)s --version          # Show version info
        """
    )
    
    parser.add_argument(
        '--mode',
        choices=['daemon', 'terminal', 'vs-code'],
        default='daemon',
        help='Execution mode (default: daemon)'
    )
    parser.add_argument(
        '--terminal',
        action='store_true',
        help='Launch terminal UI (equivalent to --mode terminal)'
    )
    parser.add_argument(
        '--daemon',
        action='store_true',
        help='Launch as daemon (equivalent to --mode daemon)'
    )
    parser.add_argument(
        '--debug',
        action='store_true',
        help='Enable debug mode'
    )
    parser.add_argument(
        '--config',
        type=str,
        help='Path to configuration file'
    )
    parser.add_argument(
        '--version',
        action='version',
        version='Neo AI Assistant v1.1.0 Enhanced Edition'
    )
    
    return parser.parse_args()

def main():
    """Main entry point for Neo AI Assistant."""
    args = parse_arguments()
    
    # Configure logging level
    if args.debug:
        logging.getLogger().setLevel(logging.DEBUG)
        logger.debug("Debug mode enabled")
    
    # Load configuration
    config = load_config(args.config)
    
    # Determine mode
    mode = args.mode
    if args.terminal:
        mode = 'terminal'
    elif args.daemon:
        mode = 'daemon'
    
    logger.info(f"Neo AI Assistant v1.1.0 - Starting in {mode} mode")
    logger.info(f"Configuration: {config.get('mode', 'lm_studio')} backend")
    
    try:
        # Import appropriate mode handler
        if mode == 'daemon':
            logger.info("Starting Neo AI Daemon...")
            from neo_ai_daemon import start_daemon
            start_daemon(config)
            
        elif mode == 'terminal':
            logger.info("Starting Neo AI Terminal UI...")
            try:
                from src.terminal_ui import ImprovedTerminalUI
                from src.ai_core import NeoAI
                
                ai = NeoAI(config)
                ui = ImprovedTerminalUI(ai)
                ui.run()
            except ImportError as e:
                logger.error(f"Terminal UI dependencies not installed: {e}")
                logger.info("To install: pip install prompt_toolkit pygments")
                sys.exit(1)
                
        elif mode == 'vs-code':
            logger.info("Starting Neo AI for VS Code Extension...")
            from neo_ai_daemon import start_daemon
            start_daemon(config)
        
        else:
            logger.error(f"Unknown mode: {mode}")
            sys.exit(1)
            
    except KeyboardInterrupt:
        logger.info("Received interrupt signal, shutting down...")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
        sys.exit(1)

if __name__ == '__main__':
    main()
