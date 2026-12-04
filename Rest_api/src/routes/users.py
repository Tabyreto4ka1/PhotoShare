from fastapi import APIRouter, Depends, status, UploadFile, File,HTTPException
from sqlalchemy.orm import Session
import cloudinary
import cloudinary.uploader
from fastapi_limiter.depends import RateLimiter
from src.database.db import get_db
from src.database.models import User
from src.repository import users as repository_users
from src.services.auth import auth_service
from src.conf.config import settings
from src.schemas import UserDb,UserShow

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me/", response_model=UserDb, description='No more than 10 requests per minute',
            dependencies=[Depends(RateLimiter(times=10, seconds=60))])
async def read_users_me(current_user: User = Depends(auth_service.get_current_user)):
    return current_user


@router.patch('/avatar', response_model=UserDb, description='No more than 10 requests per minute',
            dependencies=[Depends(RateLimiter(times=10, seconds=60))])
async def update_avatar_user(file: UploadFile = File(), current_user: User = Depends(auth_service.get_current_user),
                             db: Session = Depends(get_db)):
    cloudinary.config(
        cloud_name=settings.cloudinary_name,
        api_key=settings.cloudinary_api_key,
        api_secret=settings.cloudinary_api_secret,
        secure=True
    )

    r = cloudinary.uploader.upload(file.file, public_id=f'app/{current_user.username}', overwrite=True)
    src_url = cloudinary.CloudinaryImage(f'app/{current_user.username}')\
                        .build_url(width=250, height=250, crop='fill', version=r.get('version'))
    user = await repository_users.update_avatar(current_user.email, src_url, db)
    return user

@router.get("/profile/{username}", response_model=UserShow, description='No more than 10 requests per minute',
            dependencies=[Depends(RateLimiter(times=10, seconds=60))])
async def read_users_me(username:str, db: Session = Depends(get_db)):
    user= await repository_users.get_user_by_username(username,db)
    return user

@router.patch('/ban', response_model=UserDb, description='No more than 10 requests per minute',
            dependencies=[Depends(RateLimiter(times=10, seconds=60))])
async def ban_user(current_user: User = Depends(auth_service.get_current_user),
                   username:str="",
                             db: Session = Depends(get_db)):
    if current_user.user_type !="admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,detail="Insufficient permissions")

    user= await repository_users.get_user_by_username(username,db)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    if user.user_type =="admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,detail="Cannot ban admin")
    
    if user.banned:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="User is already banned"
        )


    user_banned=await repository_users.ban_user(user,db)
    return user_banned