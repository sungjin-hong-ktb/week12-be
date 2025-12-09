from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.user_model import Users
from app.schemas.user_schema import UserCreate, UserUpdate, PasswordUpdate
from app.utils.security import hash_password
from app.exceptions import AlreadyExistsException, InvalidDataException, NotFoundException
from app.utils.db_utils import db_transaction


class UserController:
    def __init__(self, db: Session):
        self.db = db

    def create_user(self, user_data: UserCreate) -> Users:
        """회원 생성 (Race Condition 안전)"""
        # 1차 체크 (빠른 피드백용)
        existing_email = self.db.query(Users).filter(Users.email == user_data.email).first()
        if existing_email:
            raise AlreadyExistsException("이미 사용중인 이메일입니다.")
        
        existing_nickname = self.db.query(Users).filter(Users.nickname == user_data.nickname).first()
        if existing_nickname:
            raise AlreadyExistsException("이미 사용중인 닉네임입니다.")

        try:
            new_user = Users(
                email=user_data.email,
                nickname=user_data.nickname,
                profile_image=user_data.profile_image,
                hashed_password=hash_password(user_data.password)
            )

            with db_transaction(self.db):
                self.db.add(new_user)
            
            self.db.refresh(new_user)
            return new_user

        except InvalidDataException:
            # db_transaction에서 IntegrityError를 InvalidDataException으로 변환함
            # 동시성 이슈로 인한 중복 발생 시 명확한 메시지 전달
            raise AlreadyExistsException("이미 등록된 이메일 또는 닉네임입니다.")

    def get_users(self) -> list[Users]:
        """모든 회원정보 조회"""
        return self.db.query(Users).all()

    def get_user_by_id(self, user_id: int) -> Users:
        """id로 회원정보 조회"""
        user = self.db.query(Users).filter(Users.id == user_id).first()
        if not user:
            raise NotFoundException("사용자를 찾을 수 없습니다")
        return user

    def get_user_by_email(self, email: str) -> Users | None:
        """email로 회원정보 조회 (로그인 등 내부 로직용 - None 허용)"""
        return (
            self.db.query(Users)
            .filter(Users.email == email)
            .first()
        )

    def update_user(
        self,
        user_id: int,
        user_data: UserUpdate
    ) -> Users:
        """회원정보 수정 (닉네임만 수정 가능)"""
        user = self.get_user_by_id(user_id)
        
        # 닉네임 중복 체크
        if user_data.nickname:
            existing_nickname = (
                self.db.query(Users)
                .filter(
                    Users.nickname == user_data.nickname,
                    Users.id != user_id
                )
                .first()
            )

            if existing_nickname:
                raise AlreadyExistsException("이미 사용중인 닉네임입니다.")

            user.nickname = user_data.nickname

        if user_data.profile_image is not None:
            user.profile_image = user_data.profile_image

        try:
            with db_transaction(self.db):
                pass  # commit만 수행
        except InvalidDataException:
            raise AlreadyExistsException("이미 사용중인 닉네임입니다.")

        self.db.refresh(user)
        return user

    def update_password(
        self,
        user_id: int,
        password_data: PasswordUpdate
    ) -> Users:
        """비밀번호 변경"""
        user = self.get_user_by_id(user_id)
        user.hashed_password = hash_password(password_data.password)

        with db_transaction(self.db):
            pass  # commit만 수행

        self.db.refresh(user)
        return user

    def delete_user(self, user_id: int) -> None:
        """회원정보 삭제"""
        user = self.get_user_by_id(user_id)
        with db_transaction(self.db):
            self.db.delete(user)
        return None
