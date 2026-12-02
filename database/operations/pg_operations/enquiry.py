from sqlalchemy import select, delete, desc
from database.models.pg_models.enquiry import Enquiry
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, timezone
from fastapi import HTTPException
from icecream import ic

class EnquiryCrud:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def add_enquiry(self, name: str, email: str, message: str):
        try:
            async with self.session.begin():
                enquiry = Enquiry(
                    name=name,
                    email=email,
                    message=message,
                    datetime=datetime.now(timezone.utc)
                )
                self.session.add(enquiry)
                return {"message": "Enquiry submitted successfully", "status": "success"}
        except Exception as e:
            ic(f"Error saving enquiry: {e}")
            raise HTTPException(status_code=500, detail=f"Failed to submit enquiry: {e}")

    async def fetch_enquiries(self):
        try:
            stmt = select(Enquiry).order_by(desc(Enquiry.datetime))
            result = await self.session.execute(stmt)
            enquiries = result.scalars().all()
            return [
                {
                    "id": item.id,
                    "name": item.name,
                    "email": item.email,
                    "message": item.message,
                    "datetime": item.datetime.isoformat() if item.datetime else None
                }
                for item in enquiries
            ]
        except Exception as e:
            ic(f"Error fetching enquiries: {e}")
            raise HTTPException(status_code=500, detail=f"Failed to fetch enquiries: {e}")

    async def delete_enquiry(self, enquiry_id: int):
        try:
            async with self.session.begin():
                stmt = delete(Enquiry).where(Enquiry.id == enquiry_id).returning(Enquiry.id)
                deleted_id = (await self.session.execute(stmt)).scalar_one_or_none()
                if deleted_id:
                    return {"message": "Enquiry deleted successfully", "status": "success"}
                raise HTTPException(status_code=404, detail="Enquiry not found")
        except HTTPException:
            raise
        except Exception as e:
            ic(f"Error deleting enquiry: {e}")
            raise HTTPException(status_code=500, detail=f"Failed to delete enquiry: {e}")
