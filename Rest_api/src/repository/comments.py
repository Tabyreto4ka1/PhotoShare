
from sqlalchemy.orm import Session

from src.database.models import Picture, User, Comment
from src.schemas import CommentCreate


async def comment_get(id: int, db: Session) -> Comment:
    """
    Retrieve a comment by its ID.

    :param id: The ID of the comment to retrieve.
    :type id: int
    :param db: The database session.
    :type db: Session
    :return: The requested comment, or None if it was not found.
    :rtype: Comment
    """
    comment = db.query(Comment).filter(Comment.id == id).first()
    return comment


async def create_comment(pic_id: int, content: str, user: User, db: Session) -> Comment:
    """
    Create a new comment for a specific picture.

    :param pic_id: The ID of the picture to comment on.
    :type pic_id: int
    :param content: The content of the comment.
    :type content: str
    :param user: The user who creates the comment.
    :type user: User
    :param db: The database session.
    :type db: Session
    :return: The newly created comment.
    :rtype: Comment
    """
    comment = Comment(content=content, picture_id=pic_id, user=user)

    db.add(comment)
    db.commit()
    db.refresh(comment)

    return comment


async def update_comment(comment_id: int, content: str, user: User, db: Session) -> Comment:
    """
    Update the content of a specific comment belonging to the specified user.

    :param comment_id: The ID of the comment to update.
    :type comment_id: int
    :param content: The new content of the comment.
    :type content: str
    :param user: The user who owns the comment.
    :type user: User
    :param db: The database session.
    :type db: Session
    :return: The comment with the updated content, or None if it was not found or does not belong to the user.
    :rtype: Comment
    """
    comment = db.query(Comment).filter(Comment.id == comment_id).filter(Comment.user == user).first()
    if comment:
        comment.content = content

        db.commit()
        db.refresh(comment)

    return comment


async def delete_comment(comment_id: int, db: Session) -> Comment:
    """
    Delete a specific comment from the database.

    :param comment_id: The ID of the comment to delete.
    :type comment_id: int
    :param db: The database session.
    :type db: Session
    :return: The deleted comment, or None if it was not found.
    :rtype: Comment
    """
    comment = db.query(Comment).filter(Comment.id == comment_id).first()
    if comment:

        db.delete(comment)
        db.commit()

    return comment
