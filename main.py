from fastapi import FastAPI
from api.routers import order,user,product
from database.main import Engine,Base
from fastapi.middleware.cors import CORSMiddleware

app=FastAPI()

app.include_router(user.router)
app.include_router(product.router)
app.include_router(order.router)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
@app.on_event("startup")
async def on_startup():
    async with Engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
