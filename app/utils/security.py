from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from datetime import datetime, timedelta
import jwt
import os
from dotenv import load_dotenv

# .env 파일 로드
load_dotenv()

# 보안 강화를 위한 Argon2 파라미터 튜닝
# time_cost=2, memory_cost=65536 (64MB), parallelism=1
ph = PasswordHasher(time_cost=2, memory_cost=65536, parallelism=1)

# JWT 설정 - 환경변수에서 읽기
SECRET_KEY = os.getenv("SECRET_KEY", "fallback-secret-key-for-dev-only")
ALGORITHM = os.getenv("ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "1440"))  # 기본 24시간


def hash_password(password: str) -> str:
    """비밀번호 해싱

    Args:
        password (str): 평문 비밀번호

    Returns:
        str: 해싱된 비밀번호
    """
    return ph.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """비밀번호 검증

    Args:
        plain_password (str): 평문 비밀번호
        hashed_password (str): 해싱된 비밀번호

    Returns:
        bool: 비밀번호 일치 여부
    """
    try:
        ph.verify(hashed_password, plain_password)
        return True
    except VerifyMismatchError:
        return False


def create_access_token(data: dict) -> str:
    """JWT 액세스 토큰 생성

    Args:
        data (dict): 토큰에 포함할 데이터

    Returns:
        str: JWT 토큰
    """
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt
