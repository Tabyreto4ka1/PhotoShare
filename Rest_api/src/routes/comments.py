from fastapi import APIRouter, Depends, status, UploadFile, File,HTTPException
from sqlalchemy.orm import Session
from fastapi_limiter.depends import RateLimiter
from src.database.db import get_db
from src.database.models import User
from src.repository import comments as repository_comments
from src.repository import pictures as repository_pictures
from src.services.auth import auth_service
from src.conf.config import settings
from src.schemas import CommentCreate,CommentResponse, CommentUpdate

router = APIRouter(prefix="/comments", tags=["comments"])

@router.post(
    "/create",
    response_model=CommentResponse,
    description="No more than 10 requests per minute",
    dependencies=[Depends(RateLimiter(times=10, seconds=60))]
)
async def add_comment(
    body:CommentCreate,
    current_user: User = Depends(auth_service.get_current_user),
    db: Session = Depends(get_db)):

    picture = await repository_pictures.picture_get(db,body.picture_id,)

    if picture is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Picture not found")
    
    content=body.content
    check_content="".join(content.split())

    if len(check_content)== 0:
        raise HTTPException( status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Comment can`t be empty.")

    comment=await repository_comments.create_comment(body.picture_id,body.content,current_user,db)

    return comment


@router.patch(
    "/update",
    response_model=CommentResponse,
    description="No more than 10 requests per minute",
    dependencies=[Depends(RateLimiter(times=10, seconds=60))]
)
async def update_comment(
    body:CommentUpdate,
    current_user: User = Depends(auth_service.get_current_user),
    db: Session = Depends(get_db)):

    comment = await repository_comments.comment_get(body.id,db)

    if comment is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Commenr not found")
    
    content=body.content
    check_content="".join(content.split())

    if len(check_content)== 0:
        raise HTTPException( status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Comment can`t be empty.")

    comment=await repository_comments.update_comment(body.id,body.content,current_user,db)

    return comment


@router.delete("/delete", response_model=CommentResponse, description='No more than 10 requests per minute',
            dependencies=[Depends(RateLimiter(times=10, seconds=60))])
async def delete_comment(current_user: User = Depends(auth_service.get_current_user),db: Session = Depends(get_db)
                        ,id_comment: int=0):
    
    if current_user.user_type=="moderator" or current_user.user_type=="admin":
        del_comment= await repository_comments.delete_comment(id_comment, db)

        if del_comment is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Comment not found")
        
        return del_comment
    else:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not enough permissions" )
    
