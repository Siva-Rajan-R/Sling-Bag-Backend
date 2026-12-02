from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from database.models.pg_models.products import StoreSettings, ProductCategories
from fastapi.exceptions import HTTPException
from icecream import ic

class SettingsCrud:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_settings(self):
        try:
            res = (await self.session.execute(
                select(
                    StoreSettings.id,
                    StoreSettings.delivery_charge,
                    StoreSettings.free_delivery_above,
                    StoreSettings.return_policy,
                    StoreSettings.refund_policy
                ).where(StoreSettings.id == 'default')
            )).mappings().first()

            if not res:
                # Insert default if missing
                async with self.session.begin():
                    default_settings = StoreSettings(
                        id='default',
                        delivery_charge=0,
                        free_delivery_above=999,
                        return_policy="7 Days Return & Replacement. Items must be unworn with tags attached.",
                        refund_policy="Refunds are credited to the original payment method within 3 to 5 business days."
                    )
                    self.session.add(default_settings)
                return {
                    "id": "default",
                    "delivery_charge": 0,
                    "free_delivery_above": 999,
                    "return_policy": "7 Days Return & Replacement. Items must be unworn with tags attached.",
                    "refund_policy": "Refunds are credited to the original payment method within 3 to 5 business days."
                }
            return dict(res)
        except Exception as e:
            ic(f"Error fetching store settings: {e}")
            return {
                "id": "default",
                "delivery_charge": 0,
                "free_delivery_above": 999,
                "return_policy": "7 Days Return & Replacement. Items must be unworn with tags attached.",
                "refund_policy": "Refunds are credited to the original payment method within 3 to 5 business days."
            }

    async def update_settings(self, delivery_charge: int, free_delivery_above: int, return_policy: str, refund_policy: str):
        try:
            async with self.session.begin():
                stmt = update(StoreSettings).where(StoreSettings.id == 'default').values(
                    delivery_charge=delivery_charge,
                    free_delivery_above=free_delivery_above,
                    return_policy=return_policy,
                    refund_policy=refund_policy
                ).returning(StoreSettings.id)

                updated_id = (await self.session.execute(stmt)).scalar_one_or_none()
                if not updated_id:
                    self.session.add(StoreSettings(
                        id='default',
                        delivery_charge=delivery_charge,
                        free_delivery_above=free_delivery_above,
                        return_policy=return_policy,
                        refund_policy=refund_policy
                    ))
            return {"message": "Settings updated successfully"}
        except Exception as e:
            ic(f"Error updating store settings: {e}")
            raise HTTPException(status_code=500, detail=f"Failed to update settings: {e}")

class CategoryCrud:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_categories(self):
        try:
            res = (await self.session.execute(
                select(ProductCategories.name).order_by(ProductCategories.name.asc())
            )).scalars().all()
            return {"categories": list(res)}
        except Exception as e:
            ic(f"Error fetching categories: {e}")
            return {"categories": ["women", "men", "kids"]}

    async def add_category(self, name: str):
        clean_name = name.strip().lower()
        if not clean_name:
            raise HTTPException(status_code=400, detail="Category name cannot be empty")
        try:
            async with self.session.begin():
                existing = (await self.session.execute(
                    select(ProductCategories.id).where(ProductCategories.name == clean_name)
                )).scalar_one_or_none()

                if existing:
                    return {"message": "Category already exists", "category": clean_name}

                cat = ProductCategories(name=clean_name)
                self.session.add(cat)
            return {"message": "Category added successfully", "category": clean_name}
        except Exception as e:
            ic(f"Error adding category: {e}")
            raise HTTPException(status_code=500, detail=f"Failed to add category: {e}")
