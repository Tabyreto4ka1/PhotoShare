
from sqlalchemy.orm import Session

from src.database.models import Picture, User, Tag, Transform
from src.schemas import PictureModel, PictureUpdate, TransformCreate

from cloudinary import CloudinaryImage

import qrcode
from io import BytesIO


async def create_picture(user: User, body: dict, db: Session) -> Picture:
    """
    Create a new picture in the database and associate it with the specified user and tags.

    :param user: The user who owns the picture.
    :type user: User
    :param body: The picture data, including its URL, tags, description, and public ID.
    :type body: dict
    :param db: The database session.
    :type db: Session
    :return: The newly created picture.
    :rtype: Picture
    """
    tags = body["tags"]
    tags_id = []

    if tags:
        for tag in tags:
            find = db.query(Tag).filter(Tag.name == tag).first()

            if find:
                tags_id.append(find.id)
            else:
                db_tag = Tag(name=tag)
                db.add(db_tag)
                db.flush()
                tags_id.append(db_tag.id)

    picture = Picture(
        url=body["url"],
        tags=tags_id,
        description=body["description"],
        user=user,
        public_id=body["public_id"])

    db.add(picture)
    db.commit()
    db.refresh(picture)

    return picture


async def delete_picture(user: User, db: Session, id: int) -> Picture:
    """
    Delete a specific picture belonging to the specified user.

    :param user: The user who owns the picture or has administrator privileges.
    :type user: User
    :param db: The database session.
    :type db: Session
    :param id: The ID of the picture to delete.
    :type id: int
    :return: The deleted picture, or None if the picture was not found.
    :rtype: Picture
    """
    picture = await picture_get_for_user(id, user, db)
    if picture:
        db.delete(picture)
        db.commit()

    return picture


async def picture_get_for_user(id: int, user: User, db: Session) -> Picture:
    """
    Retrieve a picture by its ID, checking the user's access permissions.

    :param id: The ID of the picture to retrieve.
    :type id: int
    :param user: The user requesting the picture. Administrators can access any picture.
    :type user: User
    :param db: The database session.
    :type db: Session
    :return: The requested picture, or None if it was not found or the user lacks access.
    :rtype: Picture
    """
    query = db.query(Picture).filter(Picture.id == id)

    if user.user_type != "admin":
        query = query.filter(Picture.user_id == user.id)

    return query.first()


async def picture_get(db: Session, id: int) -> Picture:
    """
    Retrieve a picture by its ID.

    :param db: The database session.
    :type db: Session
    :param id: The ID of the picture to retrieve.
    :type id: int
    :return: The requested picture, or None if it was not found.
    :rtype: Picture
    """
    picture = db.query(Picture).filter(Picture.id == id).first()
    return picture


async def update_picture(id: int, body: PictureUpdate, user: User, db: Session):
    """
    Update the description of a specific picture.

    :param id: The ID of the picture to update.
    :type id: int
    :param body: The data containing the updated picture description.
    :type body: PictureUpdate
    :param user: The user who owns the picture or has administrator privileges.
    :type user: User
    :param db: The database session.
    :type db: Session
    :return: The picture with the updated description, or None if it was not found or the user lacks access.
    :rtype: Picture
    """
    picture = await picture_get_for_user(id, user, db)
    if picture:
        picture.description = body.description
        db.commit()
        db.refresh(picture)
    return picture


async def create_transformed(
    public_id: str,
    body: TransformCreate,
    user: User,
    original_id: int,
    db
) -> Transform:
    """
    Create a transformed version of a picture using Cloudinary transformations.

    :param public_id: The Cloudinary public ID of the original picture.
    :type public_id: str
    :param body: The transformation parameters to apply to the picture.
    :type body: TransformCreate
    :param user: The user who creates the transformed picture.
    :type user: User
    :param original_id: The ID of the original picture.
    :type original_id: int
    :param db: The database session.
    :return: The newly created transformed picture.
    :rtype: Transform
    """
    transformations = body.model_dump(exclude_none=True)
    url = CloudinaryImage(public_id).build_url(**transformations)
    db_transform = Transform(
        url=url,
        transformations=transformations,
        user=user,
        original_id=original_id
    )

    db.add(db_transform)
    db.commit()
    db.refresh(db_transform)

    return db_transform


async def create_qr_code(db: Session, transformed_url: str):
    """
    Generate a QR code containing the specified transformed picture URL.

    :param db: The database session.
    :type db: Session
    :param transformed_url: The URL to encode in the QR code.
    :type transformed_url: str
    :return: A BytesIO buffer containing the generated QR code in PNG format.
    :rtype: BytesIO
    """
    qr = qrcode.make(transformed_url)

    buffer = BytesIO()
    qr.save(buffer, format="PNG")
    buffer.seek(0)

    return buffer


async def get_transformded_picture(db: Session, id: int):
    """
    Retrieve a transformed picture by its ID.

    :param db: The database session.
    :type db: Session
    :param id: The ID of the transformed picture to retrieve.
    :type id: int
    :return: The requested transformed picture, or None if it was not found.
    :rtype: Transform
    """
    return db.query(Transform).filter(Transform.id == id).first()
