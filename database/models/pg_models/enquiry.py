from sqlalchemy import Integer, String, Column, TIMESTAMP, Text
from configs.pg_config import Base
from datetime import datetime, timezone

class Enquiry(Base):
    __tablename__ = "enquiries"
    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, nullable=False)
    message = Column(Text, nullable=False)
    datetime = Column(TIMESTAMP(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
