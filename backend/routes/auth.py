from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from models.user import UserCreate, UserLogin
from services.auth_service import register_user, login_user, get_user_by_id
from utils.jwt_utils import decode_access_token

router = APIRouter(prefix="/auth", tags=["Authentication"])
security = HTTPBearer()


async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> dict:
    payload = decode_access_token(credentials.credentials)
    user = await get_user_by_id(payload["sub"])
    return user


async def require_admin(current_user: dict = Depends(get_current_user)) -> dict:
    if current_user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    return current_user


@router.post("/register")
async def register(user_data: UserCreate):
    return await register_user(user_data)


@router.post("/login")
async def login(user_data: UserLogin):
    return await login_user(user_data.email, user_data.password)


@router.get("/me")
async def get_me(current_user: dict = Depends(get_current_user)):
    current_user.pop("hashed_password", None)
    current_user["id"] = str(current_user.get("_id", current_user.get("id", "")))
    current_user.pop("_id", None)
    return current_user
