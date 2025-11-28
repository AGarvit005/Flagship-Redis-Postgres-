from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker, declarative_base
import redis.asyncio as redis # Note: We use the async version!

# The connection string for the Docker DB
DATABASE_URL = "postgresql+asyncpg://admin:password123@localhost:5433/flagship"
# Create Async Engine
engine = create_async_engine(DATABASE_URL, echo=True)

# Create Session Factory
SessionLocal = sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False
)

Base = declarative_base()

# Dependency Injection for FastAPI endpoints
async def get_db():
    async with SessionLocal() as session:
        yield session

redis_client = redis.Redis(host='localhost', port=6379, db=0, decode_responses=True)