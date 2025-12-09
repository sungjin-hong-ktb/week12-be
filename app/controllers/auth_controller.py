from sqlalchemy.orm import Session

from app.models.user_model import Users
from app.schemas.auth_schema import LoginResponse
from app.utils.security import verify_password, create_access_token
from app.exceptions import UnauthorizedException


class AuthController:
    def __init__(self, db: Session):
        self.db = db

    def login(self, username: str, password: str) -> LoginResponse:
        """로그인 (OAuth2 표준)

        Args:
            username (str): 사용자 이메일 (OAuth2에서는 username 필드 사용)
            password (str): 비밀번호

        Returns:
            LoginResponse: 로그인 성공 메시지 및 사용자 정보

        Raises:
            UnauthorizedException: 이메일 또는 비밀번호가 잘못된 경우
        """
        # 이메일로 사용자 조회
        user = (
            self.db.query(Users)
            .filter(Users.email == username)
            .first()
        )

        if not user:
            raise UnauthorizedException("이메일 또는 비밀번호가 잘못되었습니다")

        # 비밀번호 검증
        if not verify_password(password, user.hashed_password):
            raise UnauthorizedException("이메일 또는 비밀번호가 잘못되었습니다")

        # JWT 토큰 생성
        access_token = create_access_token(
            data={"sub": str(user.id), "email": user.email}
        )

        return LoginResponse(
            access_token=access_token,
            token_type="bearer",
            user={
                "id": user.id,
                "email": user.email,
                "nickname": user.nickname
            }
        )
