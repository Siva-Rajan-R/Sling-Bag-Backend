import asyncio
import os
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy import text
from dotenv import load_dotenv

load_dotenv("d:/Projects/Sling-Bag/Sling-Bag-Backend/.env")
DB_URL = os.getenv("DATABASE_URL")

async def migrate():
    engine = create_async_engine(DB_URL)
    async with engine.begin() as conn:
        print("Migrating products table...")
        # 1. Convert category enum to varchar if needed
        await conn.execute(text("ALTER TABLE products ALTER COLUMN category TYPE VARCHAR(100) USING category::text;"))
        # 2. Add offer_price, label, is_customizable
        await conn.execute(text("ALTER TABLE products ADD COLUMN IF NOT EXISTS offer_price INTEGER;"))
        await conn.execute(text("ALTER TABLE products ADD COLUMN IF NOT EXISTS label VARCHAR(50);"))
        await conn.execute(text("ALTER TABLE products ADD COLUMN IF NOT EXISTS is_customizable BOOLEAN DEFAULT FALSE;"))

        print("Migrating users_cart table...")
        await conn.execute(text("ALTER TABLE users_cart ADD COLUMN IF NOT EXISTS custom_instruction TEXT;"))

        print("Creating store_settings table...")
        await conn.execute(text("""
            CREATE TABLE IF NOT EXISTS store_settings (
                id VARCHAR(50) PRIMARY KEY,
                delivery_charge INTEGER DEFAULT 0,
                free_delivery_above INTEGER DEFAULT 999,
                return_policy TEXT DEFAULT '7 Days Return & Replacement. Items must be unworn with tags attached.',
                refund_policy TEXT DEFAULT 'Refunds are credited to the original payment method within 3 to 5 business days.'
            );
        """))
        await conn.execute(text("""
            INSERT INTO store_settings (id, delivery_charge, free_delivery_above, return_policy, refund_policy)
            VALUES ('default', 0, 999, '7 Days Return & Replacement. Items must be unworn with tags attached.', 'Refunds are credited to the original payment method within 3 to 5 business days.')
            ON CONFLICT (id) DO NOTHING;
        """))

        print("Creating product_categories table...")
        await conn.execute(text("""
            CREATE TABLE IF NOT EXISTS product_categories (
                id SERIAL PRIMARY KEY,
                name VARCHAR(100) UNIQUE NOT NULL
            );
        """))
        await conn.execute(text("""
            INSERT INTO product_categories (name) VALUES ('men'), ('women'), ('kids') ON CONFLICT DO NOTHING;
        """))
        # Also populate from existing products categories
        await conn.execute(text("""
            INSERT INTO product_categories (name)
            SELECT DISTINCT category FROM products WHERE category IS NOT NULL AND category != ''
            ON CONFLICT (name) DO NOTHING;
        """))

        print("Migration completed successfully!")
    await engine.dispose()

if __name__ == "__main__":
    asyncio.run(migrate())
