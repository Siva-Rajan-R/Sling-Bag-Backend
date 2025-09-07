from sqlalchemy.ext.asyncio import create_async_engine,async_sessionmaker,AsyncSession
from sqlalchemy.orm import declarative_base
import os
from dotenv import load_dotenv
load_dotenv()

DB_URL=os.getenv("DATABASE_URL")

Engine=create_async_engine(url=DB_URL)

Base=declarative_base()

AsyncLocalSession=async_sessionmaker(Engine)

async def get_async_db():
    session=AsyncLocalSession()
    try:
        yield session
    finally:
        await session.close()
