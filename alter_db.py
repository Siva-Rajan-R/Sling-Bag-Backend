import asyncio
import os
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy import text
from dotenv import load_dotenv

load_dotenv()
DB_URL = os.getenv("DATABASE_URL")
if not DB_URL:
    print("DATABASE_URL not found")
    exit(1)

async def main():
    engine = create_async_engine(url=DB_URL)
    async with engine.begin() as conn:
        print("Running alter table...")
        await conn.execute(text("ALTER TABLE orders ADD COLUMN IF NOT EXISTS payment_method VARCHAR DEFAULT 'COD';"))
        print("Successfully added column.")
    await engine.dispose()

if __name__ == "__main__":
    import sys
    if sys.platform != 'win32':
        import uvloop
        asyncio.set_event_loop_policy(uvloop.EventLoopPolicy())
    asyncio.run(main())
