from fastapi import APIRouter, Depends, HTTPException, status, Query, Path, Body
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.post_schema import Post, PostCreate, PostUpdate, PostDetail
from app.schemas.comment_schema import Comment, CommentCreate, CommentCreateRequest
from app.controllers.post_controller import PostController
from app.controllers.comment_controller import CommentController
from app.dependencies import get_current_user
from app.schemas.user_schema import User
from app.exceptions import NotFoundException, ForbiddenException

router = APIRouter(
    prefix="/posts",
    tags=["posts"]
)


@router.post(
    "/",
    response_model=Post,
    status_code=status.HTTP_201_CREATED,
    description="새로운 게시글 작성"
)
def create_post(
    post_data: PostCreate = Body(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """게시글 생성

    Args:
        post_data (PostCreate): 생성할 게시글 정보
        current_user (User): 현재 로그인한 사용자
        db (Session): 데이터베이스 세션

    Returns:
        Post: 생성된 게시글
    """
    controller = PostController(db)
    return controller.create_post(post_data, current_user.id)


@router.get(
    "/",
    response_model=list[Post],
    description="게시글 목록 조회 (댓글 개수 포함)"
)
def get_posts(
    skip: int = Query(0, ge=0, description="건너뛸 개수"),
    limit: int = Query(10, ge=1, le=100, description="최대 조회 개수"),
    db: Session = Depends(get_db)
):
    """모든 게시글 조회

    Args:
        skip (int): 건너뛸 개수
        limit (int): 최대 개수
        db (Session): 데이터베이스 세션

    Returns:
        list[Post]: 게시글 리스트
    """
    controller = PostController(db)
    return controller.get_posts(skip, limit)


@router.get(
    "/{post_id}",
    response_model=PostDetail,
    description="게시글 상세 조회 (조회수 증가)"
)
def get_post(
    post_id: int = Path(..., description="조회할 게시글 ID"),
    db: Session = Depends(get_db)
):
    controller = PostController(db)
    return controller.get_post_by_id(post_id)


@router.put(
    "/{post_id}",
    response_model=Post,
    description="게시글 수정 (작성자만 가능)"
)
def update_post(
    post_id: int = Path(..., description="수정할 게시글 ID"),
    post_data: PostUpdate = Body(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    controller = PostController(db)
    return controller.update_post(
        post_id,
        post_data,
        current_user.id
    )


@router.delete(
    "/{post_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    description="게시글 삭제 (작성자만 가능)"
)
def delete_post(
    post_id: int = Path(..., description="삭제할 게시글 ID"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    controller = PostController(db)
    controller.delete_post(post_id, current_user.id)
    return None


@router.post(
    "/{post_id}/like",
    status_code=status.HTTP_200_OK,
    description="게시글 좋아요 토글"
)
def toggle_like(
    post_id: int = Path(..., description="게시글 ID"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    controller = PostController(db)
    is_liked = controller.toggle_like(post_id, current_user.id)
    return {"liked": is_liked}

@router.get(
    "/{post_id}/like",
    status_code=status.HTTP_200_OK,
    description="게시글 좋아요 상태 확인"
)
def get_like_status(
    post_id: int = Path(..., description="게시글 ID"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    controller = PostController(db)
    is_liked = controller.get_like_status(post_id, current_user.id)
    return {"liked": is_liked}

@router.get(
    "/{post_id}/comments",
    response_model=list[Comment],
    description="특정 게시글의 댓글 목록 조회"
)
def get_post_comments(
    post_id: int = Path(..., gt=0, description="게시글 ID"),
    skip: int = Query(0, ge=0, description="건너뛸 개수"),
    limit: int = Query(10, ge=1, le=100, description="최대 조회 개수"),
    db: Session = Depends(get_db)
):
    """게시글의 모든 댓글 조회

    Args:
        post_id (int): 게시글 ID
        skip (int): 건너뛸 개수
        limit (int): 최대 개수
        db (Session): 데이터베이스 세션

    Returns:
        list[Comment]: 댓글 리스트
    """
    controller = CommentController(db)
    return controller.get_comments_by_post(post_id, skip, limit)


@router.post(
    "/{post_id}/comments",
    response_model=Comment,
    status_code=status.HTTP_201_CREATED,
    description="게시글에 새로운 댓글 작성"
)
def create_post_comment(
    post_id: int = Path(..., gt=0, description="게시글 ID"),
    comment_data: CommentCreateRequest = Body(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """게시글에 댓글 생성

    Args:
        post_id (int): 게시글 ID
        comment_data (CommentCreateRequest): 생성할 댓글 정보 (내용만)
        current_user (User): 현재 로그인한 사용자
        db (Session): 데이터베이스 세션

    Returns:
        Comment: 생성된 댓글
    """
    controller = CommentController(db)
    # Controller expects CommentCreate which needs post_id
    # We construct it manually or update controller to accept just content and post_id
    # Let's update controller call to pass CommentCreate
    
    full_comment_data = CommentCreate(content=comment_data.content, post_id=post_id)
    
    return controller.create_comment(
        full_comment_data,
        post_id,
        current_user.id
    )
