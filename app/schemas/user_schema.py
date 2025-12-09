from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator
import re

# 비밀번호 검증 공통 함수
def validate_password_complexity(v: str) -> str:
    """비밀번호 복잡도 검증

    Args:
        v (str): 검증할 비밀번호

    Returns:
        str: 검증된 비밀번호

    Raises:
        ValueError: 비밀번호 요구사항을 만족하지 않을 경우
    """
    # 대문자
    if not re.search(r'[A-Z]', v):
        raise ValueError("대문자를 최소 1개 포함해야 합니다.")
    # 소문자
    if not re.search(r'[a-z]', v):
        raise ValueError("소문자를 최소 1개 포함해야 합니다.")
    # 숫자
    if not re.search(r'[0-9]', v):
        raise ValueError("숫자를 최소 1개 포함해야 합니다.")
    # 특수문자
    if not re.search(r'[@$!%*?&]', v):
        raise ValueError("특수문자(@, $, !, %, *, ?, &)를 최소 1개 포함해야 합니다.")
    return v

class User(BaseModel):
    id: int = Field(description="사용자 ID")
    email: EmailStr = Field(description="이메일 주소")
    nickname: str = Field(description="닉네임")
    profile_image: str | None = Field(None, description="프로필 이미지 URL")

    model_config: ConfigDict = ConfigDict(from_attributes=True)

class UserCreate(BaseModel):
    email: EmailStr = Field(description="이메일 주소")
    nickname: str = Field(..., min_length=1, max_length=10, description="닉네임")
    profile_image: str | None = Field(None, description="프로필 이미지 URL")
    password: str = Field(..., min_length=8, max_length=20, description="비밀번호")
    password_confirm: str = Field(..., min_length=8, max_length=20, description="비밀번호 확인")

    # Password 유효성 검사
    @field_validator('password')
    @classmethod
    def validate_password(cls, v):
        return validate_password_complexity(v)

    # 비밀번호 일치 검사
    @field_validator('password_confirm')
    @classmethod
    def passwords_match(cls, v, info):
        if 'password' in info.data and v != info.data['password']:
            raise ValueError("비밀번호가 일치하지 않습니다.")
        return v

class UserUpdate(BaseModel):
    nickname: str | None = Field(None, min_length=1, max_length=10, description="닉네임")
    profile_image: str | None = Field(None, description="프로필 이미지 URL")

class UserBasic(BaseModel):
    """작성자 정보용 간단한 유저 스키마"""
    id: int = Field(description="사용자 ID")
    nickname: str = Field(description="닉네임")
    profile_image: str | None = Field(None, description="프로필 이미지 URL")

    model_config: ConfigDict = ConfigDict(from_attributes=True)

class PasswordUpdate(BaseModel):
    """비밀번호 변경용 스키마"""
    password: str = Field(..., min_length=8, max_length=20, description="새 비밀번호")

    @field_validator('password')
    @classmethod
    def validate_password(cls, v):
        return validate_password_complexity(v)