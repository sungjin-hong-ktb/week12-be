from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship

from app.database import Base

class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    email = Column(String, unique=True, index=True, nullable=False)
    nickname = Column(String, index=True, nullable=False)
    profile_image = Column(String, nullable=True)
    hashed_password = Column(String, nullable=False)
    # 관계: 게시글들, 댓글들, 좋아요들
    posts = relationship("Post", back_populates="author", passive_deletes=True)
    comments = relationship("Comment", back_populates="author", passive_deletes=True)
    likes = relationship("PostLike", back_populates="user", passive_deletes=True)