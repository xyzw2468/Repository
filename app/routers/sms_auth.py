from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.database import get_db
from app.models import User
from app.schemas import (
    SmsCodeRequest,
    SmsLoginRequest,
    TokenResponse,
)
from app.utils.sms import create_sms_code, verify_sms_code
from app.utils.security import create_access_token, create_refresh_token, get_current_user
from app.schemas import UserResponse

router = APIRouter(prefix="/auth/sms", tags=["短信登录"])


@router.post("/send-code", status_code=status.HTTP_200_OK)
async def send_sms_verification_code(
    request: SmsCodeRequest,
    db: AsyncSession = Depends(get_db),
):
    sms_code = await create_sms_code(db, request.phone)
    return {"message": "验证码发送成功", "expires_in": 300}


@router.post("/login", response_model=TokenResponse)
async def sms_login(
    request: SmsLoginRequest,
    db: AsyncSession = Depends(get_db),
):
    is_valid = await verify_sms_code(db, request.phone, request.code)

    if not is_valid:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="验证码错误或已过期",
        )

    result = await db.execute(select(User).where(User.phone == request.phone))
    user = result.scalar_one_or_none()

    if not user:
        user = User(
            phone=request.phone,
            is_active=True,
        )
        db.add(user)
        await db.commit()
        await db.refresh(user)

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户已被禁用",
        )

    access_token = create_access_token(data={"sub": str(user.id)})
    refresh_token = create_refresh_token(data={"sub": str(user.id)})

    from app.schemas import UserResponse

    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        user=UserResponse.model_validate(user),
    )


@router.post("/bind", status_code=status.HTTP_200_OK)
async def bind_phone(
    request: SmsLoginRequest,
    current_user: User = Depends(__import__("app.utils.security", fromlist=["get_current_user"]).get_current_user),
    db: AsyncSession = Depends(get_db),
):
    is_valid = await verify_sms_code(db, request.phone, request.code)

    if not is_valid:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="验证码错误或已过期",
        )

    result = await db.execute(select(User).where(User.phone == request.phone))
    existing_user = result.scalar_one_or_none()

    if existing_user and existing_user.id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="该手机号已被绑定",
        )

    current_user.phone = request.phone
    await db.commit()

    return {"message": "手机号绑定成功"}
