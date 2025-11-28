from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from sqlalchemy.orm import selectinload
import secrets
from . import models, schemas
import json
from .database import redis_client

# --- Environment Logic ---
async def create_environment(db: AsyncSession, env: schemas.EnvironmentCreate):
    # Generate a secure random API key for the SDK to use
    api_key = secrets.token_urlsafe(32) 
    db_env = models.Environment(name=env.name, api_key=api_key)
    db.add(db_env)
    await db.commit()
    await db.refresh(db_env)
    return db_env

async def get_environments(db: AsyncSession):
    result = await db.execute(select(models.Environment))
    return result.scalars().all()

# --- Feature Flag Logic ---
async def create_flag(db: AsyncSession, flag: schemas.FlagCreate):
    # 1. Create the Flag
    db_flag = models.FeatureFlag(**flag.model_dump())
    db.add(db_flag)
    await db.commit()
    await db.refresh(db_flag)

    # 2. Automatically create FlagEnvironment entries for ALL existing envs
    # (This ensures the flag exists in Prod/Dev but starts as OFF)
    result = await db.execute(select(models.Environment))
    envs = result.scalars().all()
    
    for env in envs:
        flag_env = models.FlagEnvironment(
            flag_id=db_flag.id,
            environment_id=env.id,
            is_on=False,        # Default to OFF
            variants=[True, False], # Default to boolean
            default_variant="False"
        )
        db.add(flag_env)
    
    await db.commit()
    return db_flag

async def get_flags(db: AsyncSession):
    result = await db.execute(select(models.FeatureFlag))
    return result.scalars().all()

async def get_config_by_sdk_key(db: AsyncSession, sdk_key: str):
    # 1. CACHE HIT? 
    # We use the SDK Key as the Redis Key for speed
    cache_key = f"sdk_config:{sdk_key}"
    cached_data = await redis_client.get(cache_key)
    
    if cached_data:
        print("⚡ Served from Redis Cache")
        return json.loads(cached_data)

    print("🐢 Cache Miss - Hitting Database")

    # 2. DATABASE LOOKUP (The slow part)
    # ... (Keep your existing DB logic here) ...
    result = await db.execute(
        select(models.Environment).where(models.Environment.api_key == sdk_key)
    )
    env = result.scalars().first()
    if not env:
        return None

    stmt = (
        select(models.FlagEnvironment, models.FeatureFlag.key)
        .join(models.FeatureFlag)
        .where(models.FlagEnvironment.environment_id == env.id)
    )
    results = await db.execute(stmt)
    
    config_map = {}
    for flag_env, flag_key in results:
        config_map[flag_key] = {
            "is_on": flag_env.is_on,
            "rules": flag_env.rules,
            "variants": flag_env.variants,
            "default_variant": flag_env.default_variant
        }
    
    # 3. CACHE WRITE (Save for next time)
    # Expires in 60 seconds so updates eventually propagate
    await redis_client.setex(cache_key, 60, json.dumps(config_map))
    
    return config_map


async def update_flag(db: AsyncSession, flag_key: str, update_data: schemas.FlagUpdate):
    # 1. Get the Flag
    result = await db.execute(select(models.FeatureFlag).where(models.FeatureFlag.key == flag_key))
    flag = result.scalars().first()
    if not flag:
        return None

    # 2. Update the FlagEnvironment entries
    # In a real app, you'd filter by Environment ID. Here we update ALL envs for simplicity.
    stmt = (
        update(models.FlagEnvironment)
        .where(models.FlagEnvironment.flag_id == flag.id)
        .values(**update_data.model_dump(exclude_unset=True))
        .returning(models.FlagEnvironment.environment_id)
    )
    
    result = await db.execute(stmt)
    updated_env_ids = result.scalars().all()
    await db.commit()

    # 3. CACHE INVALIDATION (The Fix)
    # We need to find the API Keys for these environments to clear the correct Redis keys
    print(f"🧹 Invalidating Cache for Flag: {flag_key}")
    
    for env_id in updated_env_ids:
        env_result = await db.execute(select(models.Environment).where(models.Environment.id == env_id))
        env = env_result.scalars().first()
        if env:
            # DELETE the key so the next read fetches fresh DB data
            redis_key = f"sdk_config:{env.api_key}"
            await redis_client.delete(redis_key)
            print(f"   -> Deleted Redis Key: {redis_key}")

    return flag