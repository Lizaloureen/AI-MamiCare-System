"""Clear test data from MongoDB"""
import asyncio
import sys
from pathlib import Path

backend_path = Path(__file__).parent / "backend"
sys.path.insert(0, str(backend_path))

from app.db.mongo import connect_to_mongo, get_database


async def main():
    await connect_to_mongo()
    db = get_database()
    
    # Clear test sessions
    result1 = await db.conversation_logs.delete_many({'session_id': {'$regex': '^quick_test'}})
    print(f'Cleared {result1.deleted_count} test conversations')
    
    # Clear any RAG cache
    result2 = await db.rag_cache.delete_many({})
    print(f'Cleared {result2.deleted_count} RAG cache entries')


if __name__ == "__main__":
    asyncio.run(main())
