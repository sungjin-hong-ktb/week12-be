from fastapi import APIRouter, Depends, HTTPException, status, Path, Body
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.comment_schema import Comment, CommentUpdate
from app.controllers.comment_controller import CommentController
from app.dependencies import get_current_user
from app.schemas.user_schema import User
from app.exceptions import NotFoundException, ForbiddenException

router = APIRouter(
    prefix="/comments",
    tags=["comments"]
)

@router.get(
    "/{comment_id}",
    response_model=Comment,
    description="특정 댓글 조회"
)
def get_comment(
    comment_id: int = Path(..., description="조회할 댓글 ID"),
    db: Session = Depends(get_db)
):
    controller = CommentController(db)
    return controller.get_comment_by_id(comment_id)


@router.put(
    "/{comment_id}",
    response_model=Comment,
    description="댓글 수정 (작성자만 가능)"
)
def update_comment(
    comment_id: int = Path(..., description="수정할 댓글 ID"),
    comment_data: CommentUpdate = Body(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    controller = CommentController(db)
    return controller.update_comment(
        comment_id,
        comment_data,
        current_user.id
    )


@router.delete(
    "/{comment_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    description="댓글 삭제 (작성자만 가능)"
)
def delete_comment(
    comment_id: int = Path(..., description="삭제할 댓글 ID"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    controller = CommentController(db)
    controller.delete_comment(comment_id, current_user.id)
    return None
