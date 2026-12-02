from fastapi import FastAPI
from api.routers import order, user, product, auth, enquiry, settings
from database.models.pg_models.enquiry import Enquiry
from configs.pg_config import Base, Engine
from fastapi.middleware.cors import CORSMiddleware
from icecream import ic
from contextlib import asynccontextmanager
import sys

if sys.platform != 'win32':
    import uvloop, asyncio
    asyncio.set_event_loop_policy(uvloop.EventLoopPolicy())


# FastApi App Lifecycle Manager
@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        async with Engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        ic("Database init Successfully")

        yield
    
    except Exception as e:
        ic(f"FastApi Startup Failed : {e}")
    
    finally:
        ic("FastApi Shutdown Successfully")



# init of FastAPI app
app = FastAPI(lifespan=lifespan)


# Including Fastapi Routes
app.include_router(auth.router)
app.include_router(user.router)
app.include_router(product.router)
app.include_router(order.router)
app.include_router(enquiry.router)
app.include_router(settings.router)


# Middlewares
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
