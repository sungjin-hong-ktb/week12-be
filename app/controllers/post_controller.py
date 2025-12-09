from sqlalchemy.orm import Session
from sqlalchemy import func, and_

from app.models.post_model import Post
from app.models.comment_model import Comment
from app.models.like_model import PostLike
from app.controllers.user_controller import UserController
from app.schemas.post_schema import PostCreate, PostUpdate
from app.exceptions import NotFoundException, ForbiddenException
from app.utils.db_utils import db_transaction


class PostController:
    def __init__(self, db: Session):
        self.db = db

    def create_post(
        self,
        post_data: PostCreate,
        author_id: int
    ) -> Post:
        """게시글 생성

        Args:
            post_data (PostCreate): 생성할 게시글 정보
            author_id (int): 작성자 ID

        Returns:
            Post: 생성된 게시글
        """
        # 작성자 존재 확인
        user = UserController(self.db).get_user_by_id(author_id)
        if not user:
            raise NotFoundException("작성자가 존재하지 않습니다")

        new_post = Post(
            title=post_data.title,
            content=post_data.content,
            image_url=post_data.image_url,
            author_id=author_id
        )

        with db_transaction(self.db):
            self.db.add(new_post)

        self.db.refresh(new_post)
        return new_post

    def get_posts(
        self,
        skip: int = 0,
        limit: int = 100
    ) -> list[Post]:
        """모든 게시글 조회

        Args:
            skip (int): 건너뛸 개수
            limit (int): 최대 개수

        Returns:
            list[Post]: 게시글 리스트
        """
        # 게시글과 댓글 개수 조회
        results = (
            self.db.query(
                Post,
                func.count(Comment.id).label('comment_count')
            )
            .outerjoin(Comment, Post.id == Comment.post_id)
            .group_by(Post.id)
            .order_by(Post.created_at.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )

        # Post 객체에 comment_count 추가
        posts = []
        for post, count in results:
            post.comment_count = count
            posts.append(post)

        return posts

    def get_post_by_id(self, post_id: int, increment_view: bool = True) -> Post:
        """ID로 게시글 조회 (조회수 증가 - Atomic Update)"""
        if increment_view:
            # DB 레벨에서 조회수 +1 (동시성 이슈 해결)
            self.db.query(Post).filter(Post.id == post_id).update(
                {"view_count": Post.view_count + 1},
                synchronize_session=False
            )
            with db_transaction(self.db):
                pass  # 커밋만 수행

        post = (
            self.db.query(Post)
            .filter(Post.id == post_id)
            .first()
        )

        if not post:
            raise NotFoundException("게시글을 찾을 수 없습니다")

        # 댓글 개수만 효율적으로 조회 (전체 로딩 방지)
        count = (
            self.db.query(func.count(Comment.id))
            .filter(Comment.post_id == post_id)
            .scalar()
        )
        post.comment_count = count or 0

        return post

    def update_post(
        self,
        post_id: int,
        post_data: PostUpdate,
        author_id: int
    ) -> Post:
        """게시글 수정"""
        post = self.get_post_by_id(post_id, increment_view=False)

        # 작성자 확인
        if post.author_id != author_id:
            raise ForbiddenException("게시글 수정 권한이 없습니다")

        # 실제로 전송된 필드만 가져오기 (None 값도 포함)
        update_data = post_data.model_dump(exclude_unset=True)

        # 수정
        if 'title' in update_data:
            post.title = post_data.title
        if 'content' in update_data:
            post.content = post_data.content
        if 'image_url' in update_data:
            # None 값도 허용 (이미지 삭제를 위해)
            post.image_url = post_data.image_url

        with db_transaction(self.db):
            pass

        self.db.refresh(post)
        return post

    def delete_post(
        self,
        post_id: int,
        author_id: int
    ) -> None:
        """게시글 삭제"""
        post = self.get_post_by_id(post_id, increment_view=False)

        # 작성자 확인
        if post.author_id != author_id:
            raise ForbiddenException("게시글 삭제 권한이 없습니다")

        with db_transaction(self.db):
            self.db.delete(post)

        return None

    def toggle_like(self, post_id: int, user_id: int) -> bool:
        """좋아요 토글

        Args:
            post_id (int): 게시글 ID
            user_id (int): 사용자 ID

        Returns:
            bool: 좋아요 상태 (True: 좋아요, False: 좋아요 취소)
        """
        post = self.get_post_by_id(post_id, increment_view=False)
        if not post:
            raise NotFoundException("게시글을 찾을 수 없습니다")

        existing_like = (
            self.db.query(PostLike)
            .filter(
                and_(
                    PostLike.post_id == post_id,
                    PostLike.user_id == user_id
                )
            )
            .first()
        )

        is_liked = False
        with db_transaction(self.db):
            if existing_like:
                self.db.delete(existing_like)
                post.like_count = max(0, post.like_count - 1)
                is_liked = False
            else:
                new_like = PostLike(post_id=post_id, user_id=user_id)
                self.db.add(new_like)
                post.like_count += 1
                is_liked = True
        
        self.db.refresh(post)
        return is_liked

    def get_like_status(self, post_id: int, user_id: int) -> bool:
        """좋아요 상태 확인"""
        like = (
            self.db.query(PostLike)
            .filter(
                and_(
                    PostLike.post_id == post_id,
                    PostLike.user_id == user_id
                )
            )
            .first()
        )
        return like is not None