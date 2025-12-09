from pydantic import BaseModel, Field, ConfigDict, field_validator
from datetime import datetime
from app.schemas.user_schema import UserBasic


class CommentBase(BaseModel):
    content: str = Field(..., min_length=1, description="댓글 내용")

    @field_validator('content')
    @classmethod
    def prevent_empty_strings(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("공백만으로는 내용을 작성할 수 없습니다")
        return v


class CommentCreate(CommentBase):
    post_id: int = Field(..., gt=0, description="게시글 ID")

class CommentCreateRequest(CommentBase):
    """API 요청용"""
    pass

class CommentUpdate(BaseModel):
    content: str | None = Field(default=None, min_length=1, description="댓글 내용")

    @field_validator('content')
    @classmethod
    def prevent_empty_strings(cls, v: str | None) -> str | None:
        if v is not None and not v.strip():
            raise ValueError("공백만으로는 내용을 작성할 수 없습니다")
        return v


class Comment(CommentBase):
    id: int = Field(description="댓글 ID")
    post_id: int = Field(description="게시글 ID")
    author_id: int = Field(description="작성자 ID")
    author: UserBasic = Field(description="작성자 정보")
    created_at: datetime = Field(description="생성 시간")
    updated_at: datetime = Field(description="수정 시간")

    model_config: ConfigDict = ConfigDict(from_attributes=True)
