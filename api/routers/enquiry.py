from fastapi import APIRouter, Depends, HTTPException, Query
from configs.pg_config import get_async_db, AsyncSession
from api.schemas.enquiry import EnquiryCreateSchema
from database.operations.pg_operations.enquiry import EnquiryCrud
from api.dependencies.token_verification import verify
import os
from dotenv import load_dotenv

load_dotenv()

router = APIRouter(
    tags=["Contact Enquiries"]
)

@router.post("/enquiry")
async def create_enquiry(payload: EnquiryCreateSchema, session: AsyncSession = Depends(get_async_db)):
    """
    Public endpoint for customers to submit contact inquiries.
    """
    return await EnquiryCrud(session=session).add_enquiry(
        name=payload.name,
        email=payload.email,
        message=payload.message
    )

@router.get("/enquiries")
async def get_all_enquiries(session: AsyncSession = Depends(get_async_db), user: dict = Depends(verify)):
    """
    Admin-only endpoint to list all received contact inquiries.
    """
    admin_email = os.getenv("ADMIN_EMAIL", "").strip('"\'').strip().lower()
    if user['email'].strip().lower() != admin_email:
        raise HTTPException(
            status_code=403,
            detail={"msg": "Unauthorized: Admin access required", "logout": True}
        )
    return await EnquiryCrud(session=session).fetch_enquiries()

@router.delete("/enquiry/{enquiry_id}")
async def delete_enquiry(enquiry_id: int, session: AsyncSession = Depends(get_async_db), user: dict = Depends(verify)):
    """
    Admin-only endpoint to delete an inquiry.
    """
    admin_email = os.getenv("ADMIN_EMAIL", "").strip('"\'').strip().lower()
    if user['email'].strip().lower() != admin_email:
        raise HTTPException(
            status_code=403,
            detail={"msg": "Unauthorized: Admin access required", "logout": True}
        )
    return await EnquiryCrud(session=session).delete_enquiry(enquiry_id=enquiry_id)
