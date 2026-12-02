from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.models import Admin
from app.schemas.auth import AdminLoginRequest, AdminResponse, TokenResponse
from app.services.auth import create_access_token, verify_password
from app.core.auth import get_current_admin

router = APIRouter(prefix="/auth", tags=["authentication"])


@router.post("/login", response_model=TokenResponse)
def login(credentials: AdminLoginRequest, db: Session = Depends(get_db)):
    email = str(credentials.email).lower()
    admin = db.scalar(
        select(Admin).where(Admin.email == email)
    )
    if admin is None or not verify_password(credentials.password, admin.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return TokenResponse(access_token=create_access_token(admin.id))


@router.get("/me", response_model=AdminResponse)
def get_admin_profile(admin: Admin = Depends(get_current_admin)):
    return admin
