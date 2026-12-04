from fastapi import APIRouter, Depends, status, UploadFile, File, HTTPException
from sqlalchemy.orm import Session
import cloudinary
import cloudinary.uploader
from fastapi_limiter.depends import RateLimiter
from src.database.db import get_db
from src.database.models import User
from src.repository import pictures as repository_picture
from src.services.auth import auth_service
from src.conf.config import settings
from src.schemas import PictureAdd, PictureModel,PictureUpdate, PictureUrl, TransformCreate,TransformResponse

from uuid import uuid4
from typing import Annotated
from fastapi import Form



from fastapi.responses import StreamingResponse

router = APIRouter(prefix='/pictures', tags=["picture"])

@router.post(
    "/create",
    response_model=PictureModel,
    description="No more than 10 requests per minute",
    dependencies=[Depends(RateLimiter(times=10, seconds=60))]
)
async def add_pictures(
    file: UploadFile = File(...),
    tags: Annotated[list[str], Form()] = [],
    description: str | None = Form(None),
    current_user: User = Depends(auth_service.get_current_user),
    db: Session = Depends(get_db)):

    tags = [tag.strip() for item in tags for tag in item.split(",") if tag.strip()]

    if len(tags) > 5:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Maximum 5 tags allowed"
        )

    tags_description = PictureAdd(tags=tags, description=description)

    cloudinary.config(cloud_name=settings.cloudinary_name, api_key=settings.cloudinary_api_key, api_secret=settings.cloudinary_api_secret, secure=True)

    picture_id = str(uuid4())
    public_id = f"app/{current_user.id}/{picture_id}"

    try:
        result = cloudinary.uploader.upload(file.file, public_id=public_id, overwrite=True)

    except Exception:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail="Image upload failed")

    finally:
        file.file.close()

    src_url = cloudinary.CloudinaryImage(public_id).build_url(width=250, height=250, crop="fill", version=result.get("version"))

    body = {"url":src_url, "tags":tags_description.tags, "description":tags_description.description, "public_id":public_id}

    picture = await repository_picture.create_picture(current_user, body, db)

    return picture



@router.post("/pictures/{picture_to_transform_id}/transforms/",response_model=TransformResponse,)
async def create_transform(picture_to_transform_id: int,body: TransformCreate,
                        db: Session = Depends(get_db),current_user: User = Depends(auth_service.get_current_user)):
    
    picture = await repository_picture.picture_get_for_user(picture_to_transform_id,current_user,db)

    if picture is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Picture not found")
    
    cloudinary.config(cloud_name=settings.cloudinary_name, api_key=settings.cloudinary_api_key, api_secret=settings.cloudinary_api_secret, secure=True)
    public_id=picture.public_id

    transformed=await repository_picture.create_transformed(public_id,body,current_user, picture_to_transform_id, db )
    

    return transformed


@router.put("/{id}", response_model=PictureModel, description='No more than 10 requests per minute',
            dependencies=[Depends(RateLimiter(times=10, seconds=60))])
async def update_picture(id:int, body:PictureUpdate, db:Session=Depends(get_db),
                         current_user: User = Depends(auth_service.get_current_user)):
    update_picture=await repository_picture.update_picture(id,body,current_user,db)
    if update_picture is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Picture not found")
    return update_picture


@router.delete("/delete", response_model=PictureModel, description='No more than 10 requests per minute',
            dependencies=[Depends(RateLimiter(times=10, seconds=60))])
async def delete_picture(current_user: User = Depends(auth_service.get_current_user),db: Session = Depends(get_db)
                        ,id_picture: int=0):
    del_picture= await repository_picture.delete_picture(current_user, db, id_picture)
    if del_picture is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Picture not found")
    return del_picture


@router.get("/pictures/{id}", response_model=PictureUrl, description='No more than 10 requests per minute',
            dependencies=[Depends(RateLimiter(times=10, seconds=60))])
async def picture_get(db:Session=Depends(get_db), id: int=0,current_user: User = Depends(auth_service.get_current_user)):
    picture = await repository_picture.picture_get_for_user(id, current_user, db)
    if picture is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Picture not found")
    return {"url": picture.url}


@router.get("/transforms/{transform_id}/qr_code", description='No more than 10 requests per minute',
            dependencies=[Depends(RateLimiter(times=10, seconds=60))])
async def qr_code(db:Session=Depends(get_db), transform_id: int=0):
    transform_picture= await repository_picture.get_transformded_picture(db,transform_id)
    if transform_picture is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Picture not found")
    qr= await repository_picture.create_qr_code(db,transform_picture.url)
    
    return StreamingResponse(qr,media_type="image/png")

@router.get("/transformed/{id}", response_model=PictureUrl, description='No more than 10 requests per minute',
            dependencies=[Depends(RateLimiter(times=10, seconds=60))])
async def transform_picture_get(db:Session=Depends(get_db), id: int=0):
    picture= await repository_picture.get_transformded_picture(db,id)
    if picture is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Picture not found")
    return {"url": picture.url}