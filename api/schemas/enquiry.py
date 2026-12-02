from pydantic import BaseModel, EmailStr

class EnquiryCreateSchema(BaseModel):
    name: str
    email: EmailStr
    message: str
