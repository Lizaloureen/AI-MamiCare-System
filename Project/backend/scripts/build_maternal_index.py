#!/usr/bin/env python3
"""
CLI script to rebuild the maternal health knowledge index.

Usage:
    python scripts/build_maternal_index.py                  # Use existing cache
    python scripts/build_maternal_index.py --refresh        # Force refresh all sources
    python scripts/build_maternal_index.py --clear-cache    # Clear status cache and rebuild
    python scripts/build_maternal_index.py --status         # Show status summary
"""

import argparse
import asyncio
import sys
import logging
from pathlib import Path

# Add parent directory to path to import app modules
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.rag.index import build_index
from app.rag.source_status import clear_status_cache, get_status_summary

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)


async def main():
    parser = argparse.ArgumentParser(
        description="Build maternal health knowledge index from curated sources"
    )
    parser.add_argument(
        "--refresh",
        action="store_true",
        help="Force refresh all sources (ignore existing cache)"
    )
    parser.add_argument(
        "--clear-cache",
        action="store_true",
        help="Clear source status cache before rebuilding"
    )
    parser.add_argument(
        "--status",
        action="store_true",
        help="Show current status cache summary and exit"
    )
    
    args = parser.parse_args()
    
    # Show status summary and exit
    if args.status:
        summary = get_status_summary()
        print("\n=== Source Status Cache Summary ===")
        print(f"OK:                      {summary['ok']}")
        print(f"Dead (404):              {summary['dead']}")
        print(f"Requires Manual Snapshot: {summary['requires_manual_snapshot']}")
        print(f"Blocked:                 {summary['blocked']}")
        print(f"Unknown:                 {summary['unknown']}")
        print(f"Total:                   {summary['total']}")
        return 0
    
    # Clear cache if requested
    if args.clear_cache:
        logger.info("Clearing source status cache...")
        clear_status_cache()
        logger.info("Status cache cleared")
    
    # Build index
    logger.info("="*60)
    logger.info("MamiCare - Maternal Health Knowledge Index Builder")
    logger.info("="*60)
    logger.info("")
    logger.info("Building index from:")
    logger.info("  • 50+ authoritative sources (WHO, UNICEF, CDC, NHS, etc.)")
    logger.info("  • Manual snapshots in local_docs/ directory")
    logger.info("")
    
    force = args.refresh
    if force:
        logger.info("Force refresh enabled - will re-download all sources")
    else:
        logger.info("Using cached sources where available")
    
    logger.info("")
    logger.info("This may take several minutes...")
    logger.info("")
    
    try:
        await build_index(force=force)
        logger.info("")
        logger.info("="*60)
        logger.info("SUCCESS: Maternal health knowledge index built!")
        logger.info("="*60)
        logger.info("")
        
        # Show final status summary
        summary = get_status_summary()
        print("=== Final Source Status Summary ===")
        print(f"Successfully loaded:     {summary['ok']}")
        print(f"Dead URLs (404):         {summary['dead']}")
        print(f"Need manual snapshots:   {summary['requires_manual_snapshot']}")
        print(f"Blocked:                 {summary['blocked']}")
        print(f"Not yet attempted:       {summary['unknown']}")
        print("")
        
        if summary['requires_manual_snapshot'] > 0:
            print("TIP: Add manual snapshots for blocked sources in:")
            print("     backend/app/rag/knowledge_base/local_docs/")
            print("     See README.md in that directory for instructions.")
            print("")
        
        return 0
        
    except Exception as exc:
        logger.error("")
        logger.error("="*60)
        logger.error(f"ERROR: Index build failed: {exc}")
        logger.error("="*60)
        logger.error("", exc_info=True)
        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
