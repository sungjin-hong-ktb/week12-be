from pydantic import BaseModel, Field


class LoginResponse(BaseModel):
    access_token: str = Field(description="JWT 액세스 토큰")
    token_type: str = Field(default="bearer", description="토큰 타입")
    user: dict = Field(description="사용자 정보")
