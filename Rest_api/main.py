from fastapi import FastAPI
from fastapi_limiter import FastAPILimiter
import redis.asyncio as redis
from src.routes import  users,auth, pictures,comments
from src.conf.config import settings
from fastapi.middleware.cors import CORSMiddleware
app = FastAPI()
origins = [ 
    "*"
    ]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(users.router, prefix='/api')
app.include_router(auth.router, prefix='/api')
app.include_router(pictures.router, prefix='/api')
app.include_router(comments.router, prefix='/api')


@app.get("/")
def read_root():
    return {"message": "Hello World"}

@app.on_event("startup")
async def startup():
    r = redis.Redis(
        host=settings.redis_host,
        port=settings.redis_port,
        db=0,
        encoding="utf-8",
        decode_responses=True,
    )

    await FastAPILimiter.init(r)