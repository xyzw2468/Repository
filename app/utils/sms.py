import random
from datetime import datetime, timedelta
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.models import SmsCode
from app.config import settings


def generate_sms_code(length: int = 6) -> str:
    return "".join([str(random.randint(0, 9)) for _ in range(length)])


async def send_sms_code(phone: str, code: str) -> bool:
    if settings.SMS_PROVIDER == "mock":
        print(f"[模拟发送短信] 手机号: {phone}, 验证码: {code}")
        return True

    return False


async def create_sms_code(db: AsyncSession, phone: str, expires_minutes: int = 5) -> SmsCode:
    code = generate_sms_code()
    expires_at = datetime.utcnow() + timedelta(minutes=expires_minutes)

    sms_code = SmsCode(
        phone=phone,
        code=code,
        expires_at=expires_at,
    )

    db.add(sms_code)
    await db.commit()
    await db.refresh(sms_code)

    await send_sms_code(phone, code)

    return sms_code


async def verify_sms_code(db: AsyncSession, phone: str, code: str) -> bool:
    result = await db.execute(
        select(SmsCode)
        .where(SmsCode.phone == phone, SmsCode.code == code, SmsCode.used == False)
        .order_by(SmsCode.created_at.desc())
    )

    sms_code = result.scalar_one_or_none()

    if not sms_code:
        return False

    if sms_code.expires_at < datetime.utcnow():
        return False

    sms_code.used = True
    await db.commit()

    return True
