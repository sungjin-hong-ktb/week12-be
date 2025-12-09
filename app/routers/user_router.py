from fastapi import APIRouter, Depends, HTTPException, status, Path, Body
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.user_schema import UserCreate, UserUpdate, User, PasswordUpdate
from app.controllers.user_controller import UserController
from app.dependencies import get_current_user

router = APIRouter(
    prefix="/api/users",
    tags=["users"],
)

@router.post(
    "/",
    response_model=User,
    status_code=status.HTTP_201_CREATED,
    description="새로운 사용자 생성"
)
def create_user(user: UserCreate, db: Session = Depends(get_db)):
    try:
        controller = UserController(db)
        return controller.create_user(user)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

@router.get(
    "/",
    response_model=list[User],
    status_code=status.HTTP_200_OK,
    description="모든 사용자 목록 조회"
)
def get_users(db: Session = Depends(get_db)):
    controller = UserController(db)
    return controller.get_users()

@router.get(
    "/{user_id}",
    response_model=User,
    status_code=status.HTTP_200_OK,
    description="특정 사용자 조회"
)
def get_user(
    user_id: int = Path(..., description="조회할 사용자 ID"),
    db: Session = Depends(get_db)
):
    controller = UserController(db)
    return controller.get_user_by_id(user_id)

@router.put(
    "/{user_id}",
    response_model=User,
    status_code=status.HTTP_200_OK,
    description="사용자 정보 수정 (본인만 가능)"
)
def update_user(
    user_id: int = Path(..., description="수정할 사용자 ID"),
    user: UserUpdate = Body(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="본인만 수정할 수 있습니다"
        )

    try:
        controller = UserController(db)
        return controller.update_user(user_id, user)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

@router.patch(
    "/{user_id}/password",
    response_model=User,
    status_code=status.HTTP_200_OK,
    description="비밀번호 변경 (본인만 가능)"
)
def update_password(
    user_id: int = Path(..., description="사용자 ID"),
    password_data: PasswordUpdate = Body(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="본인만 수정할 수 있습니다"
        )

    try:
        controller = UserController(db)
        return controller.update_password(user_id, password_data)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

@router.delete(
    "/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    description="사용자 삭제 (본인만 가능)"
)
def delete_user(
    user_id: int = Path(..., description="삭제할 사용자 ID"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="본인만 삭제할 수 있습니다"
        )

    controller = UserController(db)
    controller.delete_user(user_id)
    return None
