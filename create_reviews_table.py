import asyncio
import os
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy import text
from dotenv import load_dotenv

load_dotenv("d:/Projects/Sling-Bag/Sling-Bag-Backend/.env")
DB_URL = os.getenv("DATABASE_URL")

async def create_reviews_table():
    engine = create_async_engine(DB_URL)
    async with engine.begin() as conn:
        print("Creating product_reviews table...")
        await conn.execute(text("""
            CREATE TABLE IF NOT EXISTS product_reviews (
                id SERIAL PRIMARY KEY,
                product_id VARCHAR NOT NULL REFERENCES products(id) ON DELETE CASCADE,
                user_name VARCHAR NOT NULL,
                user_email VARCHAR,
                rating INTEGER NOT NULL CHECK (rating >= 1 AND rating <= 5),
                comment TEXT NOT NULL,
                datetime TIMESTAMP WITH TIME ZONE DEFAULT NOW()
            );
        """))
        await conn.execute(text("CREATE INDEX IF NOT EXISTS idx_product_reviews_pid ON product_reviews(product_id);"))
        print("product_reviews table created successfully!")
    await engine.dispose()

if __name__ == "__main__":
    asyncio.run(create_reviews_table())
