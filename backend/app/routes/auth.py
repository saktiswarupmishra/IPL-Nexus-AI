"""
IPL Intelligence Hub - Auth Routes
"""
from fastapi import APIRouter, HTTPException, Depends
from app.models.user import UserRegister, UserLogin, TokenResponse
from app.services.auth_service import register_user, login_user, get_user_profile
from app.middleware.auth_middleware import get_current_user

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


@router.post("/register", response_model=TokenResponse)
async def register(user_data: UserRegister):
    try:
        return await register_user(user_data)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/login", response_model=TokenResponse)
async def login(login_data: UserLogin):
    try:
        return await login_user(login_data)
    except ValueError as e:
        raise HTTPException(status_code=401, detail=str(e))


@router.get("/me")
async def me(current_user: dict = Depends(get_current_user)):
    try:
        profile = await get_user_profile(current_user["sub"])
        return {"user": profile}
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.post("/refresh")
async def refresh_token(current_user: dict = Depends(get_current_user)):
    from app.utils.security import create_access_token
    new_token = create_access_token({
        "sub": current_user["sub"],
        "email": current_user["email"],
        "username": current_user["username"],
        "role": current_user.get("role", "user")
    })
    return {"access_token": new_token, "token_type": "bearer"}
