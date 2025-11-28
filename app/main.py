from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
from sqlalchemy import func,select # Add this to imports
from . import models, schemas, crud, database

app = FastAPI(title="FlagShip Control Plane")

# Dependency to get DB session per request
async def get_db():
    async with database.SessionLocal() as session:
        yield session

@app.get("/")
async def root():
    return {"message": "FlagShip Control Plane is Running"}

# --- Environment Routes ---
@app.post("/environments/", response_model=schemas.Environment)
async def create_environment(env: schemas.EnvironmentCreate, db: AsyncSession = Depends(get_db)):
    return await crud.create_environment(db, env)

@app.get("/environments/", response_model=List[schemas.Environment])
async def list_environments(db: AsyncSession = Depends(get_db)):
    return await crud.get_environments(db)

# --- Flag Routes ---
@app.post("/flags/", response_model=schemas.Flag)
async def create_flag(flag: schemas.FlagCreate, db: AsyncSession = Depends(get_db)):
    # Check if key exists
    # (omitted for brevity, but you'd normally check uniqueness here)
    return await crud.create_flag(db, flag)

@app.get("/flags/", response_model=List[schemas.Flag])
async def list_flags(db: AsyncSession = Depends(get_db)):
    return await crud.get_flags(db)

@app.get("/sdk/config")
async def get_sdk_config(sdk_key: str, db: AsyncSession = Depends(get_db)):
    config = await crud.get_config_by_sdk_key(db, sdk_key)
    if config is None:
        raise HTTPException(status_code=401, detail="Invalid SDK Key")
    return config

@app.patch("/flags/{flag_key}")
async def update_flag_rules(
    flag_key: str, 
    flag_data: schemas.FlagUpdate, 
    db: AsyncSession = Depends(get_db)
):
    updated = await crud.update_flag(db, flag_key, flag_data)
    if not updated:
        raise HTTPException(status_code=404, detail="Flag not found")
    return {"status": "ok", "message": "Flag updated and cache cleared"}



# 1. Update the Event Ingestion
@app.post("/events")
async def track_event(event: schemas.Event, db: AsyncSession = Depends(get_db)):
    # Create DB Record
    db_event = models.FlagEvent(
        flag_key=event.flag_key,
        variant=str(event.variant),
        user_id=event.user_id
    )
    db.add(db_event)
    await db.commit()
    
    print(f"💾 SAVED EVENT: {event.user_id} -> {event.flag_key}")
    return {"status": "recorded"}

# 2. Add a Stats Endpoint (To view the results)
@app.get("/stats/{flag_key}")
async def get_flag_stats(flag_key: str, db: AsyncSession = Depends(get_db)):
    """
    Returns the count of users for each variant.
    SQL: SELECT variant, COUNT(*) FROM flag_events WHERE key=X GROUP BY variant
    """
    stmt = (
        select(models.FlagEvent.variant, func.count(models.FlagEvent.id))
        .where(models.FlagEvent.flag_key == flag_key)
        .group_by(models.FlagEvent.variant)
    )
    
    result = await db.execute(stmt)
    stats = {row[0]: row[1] for row in result}
    
    return {
        "flag_key": flag_key,
        "stats": stats # e.g. {"True": 10, "False": 5}
    }