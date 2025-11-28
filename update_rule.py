import asyncio
from sqlalchemy import select, update
from app.database import engine, AsyncSession
from app.models import FlagEnvironment, FeatureFlag

# EDIT THIS: The Key you want to target
FLAG_KEY = "new-payment-flow" 

async def add_targeting_rule():
    async with AsyncSession(engine) as session:
        # 1. Find the Flag ID
        result = await session.execute(select(FeatureFlag).where(FeatureFlag.key == FLAG_KEY))
        flag = result.scalars().first()
        if not flag:
            print("Flag not found!")
            return

        # 2. Define the Rule: "VIP users get the feature"
        new_rules = [
            {
                "attribute": "email",
                "operator": "CONTAINS",
                "value": "@vip.com",
                "variant": True # Force ON
            },
            {
                "attribute": "plan",
                "operator": "EQUALS",
                "value": "premium",
                "variant": True # Force ON
            }
        ]

        # 3. Update the FlagEnvironment (Targeting the Production Env)
        # Note: In a real app, we'd look up the specific Environment ID. 
        # Here we just update all environments for simplicity.
        stmt = (
            update(FlagEnvironment)
            .where(FlagEnvironment.flag_id == flag.id)
            .values(rules=new_rules, is_on=True)
        )
        
        await session.execute(stmt)
        await session.commit()
        print(f"Updated rules for {FLAG_KEY}")

if __name__ == "__main__":
    asyncio.run(add_targeting_rule())