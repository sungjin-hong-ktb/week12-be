from pydantic import BaseModel, Field, ConfigDict, field_validator
from typing import List
from datetime import datetime
from app.schemas.user_schema import UserBasic

# 순환 참조 방지를 위해 TYPE_CHECKING 사용 안함 (Detail에서 comments 제거하므로)

class PostBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=100, description="게시글 제목")
    content: str = Field(..., min_length=1, description="게시글 내용")
    image_url: str | None = Field(default=None, description="이미지 URL")

    @field_validator('title', 'content')
    @classmethod
    def prevent_empty_strings(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("공백만으로는 내용을 작성할 수 없습니다")
        return v


class PostCreate(PostBase):
    pass


class PostUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=100, description="게시글 제목")
    content: str | None = Field(default=None, min_length=1, description="게시글 내용")
    image_url: str | None = Field(default=None, description="이미지 URL")
    
    @field_validator('title', 'content')
    @classmethod
    def prevent_empty_strings(cls, v: str | None) -> str | None:
        if v is not None and not v.strip():
            raise ValueError("공백만으로는 내용을 작성할 수 없습니다")
        return v


class Post(PostBase):
    id: int = Field(description="게시글 ID")
    author_id: int = Field(gt=0, description="작성자 ID")
    author: UserBasic = Field(description="작성자 정보")
    created_at: datetime = Field(description="생성 시간")
    updated_at: datetime = Field(description="수정 시간")
    like_count: int = Field(default=0, ge=0, description="좋아요 수")
    view_count: int = Field(default=0, ge=0, description="조회수")
    comment_count: int = Field(default=0, ge=0, description="댓글 수")

    model_config: ConfigDict = ConfigDict(from_attributes=True)


# 상세 조회용
class PostDetail(Post):
    # 성능 문제 방지를 위해 comments 리스트 제거.
    # 댓글은 별도의 pagination API로 불러오는 것이 원칙입니다.
    pass