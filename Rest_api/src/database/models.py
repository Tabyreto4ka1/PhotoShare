from sqlalchemy import Column, Integer, String, Boolean, JSON, ForeignKey, DateTime
from sqlalchemy.orm import relationship, declarative_base
from datetime import datetime, timezone
Base = declarative_base()


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    user_type = Column(String(30), default="user")
    username = Column(String(150), nullable=False, unique=True)
    email = Column(String(150), nullable=False, unique=True)
    password = Column(String(255), nullable=False)
    refresh_token = Column(String(255), nullable=True)
    confirmed = Column(Boolean, default=False)
    avatar = Column(String(255), nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))
    banned =Column(Boolean, default=False)

    pictures = relationship(
        "Picture",
        back_populates="user",
        cascade="all, delete-orphan")

    transforms = relationship(
        "Transform",
        back_populates="user",
        cascade="all, delete-orphan")
    comments = relationship("Comment", back_populates="user", cascade="all, delete-orphan")


class Picture(Base):
    __tablename__ = "pictures"

    id = Column(Integer, primary_key=True)
    url = Column(String(255), nullable=False)
    tags = Column(JSON, nullable=False, default=list)
    description = Column(String(500), nullable=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    public_id=Column(String(255), nullable=False)


    user = relationship("User", back_populates="pictures")
    comments = relationship("Comment", back_populates="picture", cascade="all, delete-orphan")


class Tag(Base):
    __tablename__ = "tags"

    id = Column(Integer, primary_key=True)
    name = Column(String(100), unique=True, nullable=False)


class Transform(Base):
    __tablename__ = "transforms"

    id = Column(Integer, primary_key=True)
    url = Column(String(2048), nullable=False)
    original_id = Column(Integer,nullable=False)
    user_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False)
    transformations = Column(JSON, nullable=False)

    user = relationship("User", back_populates="transforms")

class Comment(Base):
    __tablename__ = "comments"

    id = Column(Integer, primary_key=True)
    content = Column(String(1000), nullable=False)
    created_at = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True),nullable=False,default=lambda: datetime.now(timezone.utc),onupdate=lambda: datetime.now(timezone.utc))
    picture_id = Column(Integer, ForeignKey("pictures.id", ondelete="CASCADE"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)

    picture = relationship("Picture", back_populates="comments")
    user = relationship("User", back_populates="comments")