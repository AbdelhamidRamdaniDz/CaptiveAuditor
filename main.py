#!/usr/bin/env python3
"""
Cisco Auditor Pro - Main Entry Point
====================================
Enterprise-grade captive portal security auditor.

Usage:
    python main.py                    # Use config/settings.yaml
    python main.py --config custom.yaml
"""

import asyncio
import sys
import argparse
from pathlib import Path
from loguru import logger

from src.config import AppConfig
from src.engine import AuditEngine


def setup_logger(config: AppConfig):
    """Configure loguru logger based on config."""
    logger.remove()  # Remove default handler

    log_format = (
        "<green>{time:HH:mm:ss}</green> | "
        "<level>{level: <8}</level> | "
        "<cyan>{message}</cyan>"
    )

    logger.add(
        sys.stdout,
        format=log_format,
        level=config.logging.level,
        colorize=True
    )


async def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Cisco Auditor Pro v6.0 - Enterprise Security Assessment Tool",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s                           # Use default config (config/settings.yaml)
  %(prog)s --config settings.yaml    # Custom config file
  %(prog)s --wordlist codes.txt      # Override wordlist location
        """
    )

    parser.add_argument(
        "--config",
        type=str,
        default="config/settings.yaml",
        help="Path to configuration file (default: config/settings.yaml)"
    )

    parser.add_argument(
        "--wordlist",
        type=str,
        help="Override wordlist path from config"
    )

    parser.add_argument(
        "--output",
        type=str,
        help="Override output directory for reports"
    )

    args = parser.parse_args()

    try:
        # 1. Load configuration
        logger.info("📖 Loading configuration...")
        config = AppConfig.load(args.config)

        # 2. Override parameters if provided
        if args.wordlist:
            config.files.wordlist = args.wordlist
            logger.info(f"   └── Wordlist override: {args.wordlist}")

        if args.output:
            config.files.output_dir = args.output
            logger.info(f"   └── Output override: {args.output}")

        # 3. Setup logging
        setup_logger(config)

        logger.info("✅ Configuration loaded successfully")
        logger.info(f"   └── Target: {config.target.url}")
        logger.info(f"   └── Wordlist: {config.files.wordlist}")
        logger.info(f"   └── Workers: {config.performance.max_concurrent}")

        # 4. Validate wordlist exists
        if not Path(config.files.wordlist).exists():
            logger.error(f"❌ Wordlist not found: {config.files.wordlist}")
            return 1

        # 5. Initialize and run engine
        engine = AuditEngine(config)
        await engine.start()

        return 0

    except FileNotFoundError as e:
        logger.critical(f"❌ Configuration file not found: {e}")
        return 1

    except ValueError as e:
        logger.critical(f"❌ Configuration validation error: {e}")
        return 1

    except KeyboardInterrupt:
        logger.warning("\n⚠️  Audit interrupted by user (Ctrl+C)")
        return 130

    except Exception as e:
        logger.critical(f"❌ Unexpected error: {e}", exc_info=True)
        return 1


if __name__ == "__main__":
    # Windows asyncio event loop fix
    if sys.platform == "win32":
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

    # Run async main
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
