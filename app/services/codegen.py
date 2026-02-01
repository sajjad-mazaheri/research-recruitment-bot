import random
from sqlalchemy import select, func
from sqlalchemy.orm import Session
from app.models.codes_pool import CodePool

def seed_pool(db: Session):
    # Pre-seed 0000-9999 if empty
    cnt = db.execute(select(func.count()).select_from(CodePool)).scalar_one()
    if cnt == 0:
        for i in range(10000):
            code = f"{i:04d}"
            db.add(CodePool(code=code, is_used=False))
        db.commit()

def assign_code4(db: Session, participant_id: int) -> str:
    # Random free code
    code_row = db.execute(
        select(CodePool).where(CodePool.is_used == False).order_by(func.random()).limit(1)
    ).scalars().first()
    if not code_row:
        raise RuntimeError("No available 4-digit codes.")
    code_row.is_used = True
    code_row.assigned_to = participant_id
    db.add(code_row)
    db.commit()
    return code_row.code
