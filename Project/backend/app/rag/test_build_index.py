"""Test script to build FAISS index with all features.

Run with: python -m backend.app.rag.test_build_index
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).resolve().parent.parent.parent.parent
sys.path.insert(0, str(project_root))

from backend.app.rag.build_index import build_index

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Build FAISS knowledge base index")
    parser.add_argument(
        "--force-download",
        action="store_true",
        help="Force re-download of all manifest sources (bypass cache)"
    )
    
    args = parser.parse_args()
    
    print("\n" + "="*70)
    print("BUILDING FAISS INDEX WITH ADVANCED FEATURES")
    print("="*70)
    print("\nFeatures enabled:")
    print("  1. Document expansion (local_docs + manifest + extra_sources.txt)")
    print("  2. Quality ranking (WHO/UNICEF/CDC prioritized)")
    print("  3. Document classification (topic/stage/severity)")
    print("  4. Embeddings cache (avoid recomputing)")
    print("\n" + "="*70 + "\n")
    
    try:
        build_index(force_download=args.force_download)
        print("\n" + "="*70)
        print("INDEX BUILD COMPLETED SUCCESSFULLY!")
        print("="*70 + "\n")
    except Exception as e:
        print("\n" + "="*70)
        print("INDEX BUILD FAILED!")
        print("="*70)
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
