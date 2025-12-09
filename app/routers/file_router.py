from fastapi import APIRouter, UploadFile, File, HTTPException, status
from fastapi.staticfiles import StaticFiles
import shutil
import os
import uuid
from pathlib import Path

router = APIRouter(
    prefix="/api/files",
    tags=["files"]
)

# 환경변수에서 읽거나 기본값 사용
UPLOAD_DIR = os.getenv("UPLOAD_DIR", "static/uploads")
MAX_FILE_SIZE = int(os.getenv("MAX_FILE_SIZE", str(10 * 1024 * 1024)))  # 기본 10MB

# 허용된 파일 확장자와 MIME 타입 매핑
ALLOWED_FILE_TYPES = {
    ".jpg": ["image/jpeg"],
    ".jpeg": ["image/jpeg"],
    ".png": ["image/png"],
    ".gif": ["image/gif"],
    ".webp": ["image/webp"]
}

# 업로드 디렉토리 생성
os.makedirs(UPLOAD_DIR, exist_ok=True)

@router.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    """파일 업로드 (이미지만 허용)

    Args:
        file (UploadFile): 업로드할 파일

    Returns:
        dict: 업로드된 파일의 URL

    Raises:
        HTTPException: 파일 검증 실패 또는 업로드 중 오류 발생
    """
    # 파일명 검증
    if not file.filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="파일명이 없습니다."
        )

    # 파일 확장자 검증
    file_ext = Path(file.filename).suffix.lower()
    if file_ext not in ALLOWED_FILE_TYPES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"지원하지 않는 파일 형식입니다. 허용된 형식: {', '.join(ALLOWED_FILE_TYPES.keys())}"
        )

    # MIME 타입 검증
    if file.content_type not in ALLOWED_FILE_TYPES[file_ext]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"파일 형식({file.content_type})이 확장자({file_ext})와 일치하지 않습니다."
        )

    # 파일 내용 스트림 처리 (메모리 효율성 개선)
    try:
        # 파일명 생성
        file_name = f"{uuid.uuid4()}{file_ext}"
        file_path = os.path.join(UPLOAD_DIR, file_name)

        # 청크 단위로 읽어서 저장 (대용량 파일 대응)
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
            
        # 저장 후 파일 크기 확인
        saved_file_size = os.path.getsize(file_path)
        
        if saved_file_size == 0:
            os.remove(file_path)
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="빈 파일은 업로드할 수 없습니다."
            )

        if saved_file_size > MAX_FILE_SIZE:
            os.remove(file_path)
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail=f"파일 크기가 너무 큽니다. 최대 크기: {MAX_FILE_SIZE / (1024 * 1024):.1f}MB"
            )

        # URL 반환
        return {"url": f"/static/uploads/{file_name}"}

    except IOError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"파일 저장 중 오류가 발생했습니다: {str(e)}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="파일 업로드 중 알 수 없는 오류가 발생했습니다."
        )
