from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.exc import SQLAlchemyError

from app.routers import user_router, post_router, comment_router, auth_router, file_router
from app.exceptions import AppException

app = FastAPI(
    title="Community API",
    description="커뮤니티 백엔드 API",
    version="1.0.0"
)

# 정적 파일 및 템플릿 설정
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

@app.exception_handler(AppException)
async def app_exception_handler(request: Request, exc: AppException):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": exc.__class__.__name__,
            "message": exc.message,
            "path": request.url.path
        }
    )

@app.exception_handler(SQLAlchemyError)
async def sqlalchemy_exception_handler(request: Request, exc: SQLAlchemyError):
    return JSONResponse(
        status_code=500,
        content={
            "error": "DatabaseError",
            "message": "데이터베이스 오류가 발생했습니다",
            "path": request.url.path
        }
    )

# API 라우터를 /api prefix로 등록
app.include_router(auth_router.router, prefix="/api")
app.include_router(user_router.router)
app.include_router(post_router.router, prefix="/api")
app.include_router(comment_router.router, prefix="/api")
app.include_router(file_router.router)

# 프론트엔드 라우터
@app.get("/", response_class=HTMLResponse)
async def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})

@app.get("/signup", response_class=HTMLResponse)
async def signup_page(request: Request):
    return templates.TemplateResponse("signup.html", {"request": request})

@app.get("/posts/create", response_class=HTMLResponse)
async def post_create_page(request: Request):
    return templates.TemplateResponse("post_form.html", {"request": request})

@app.get("/posts/{post_id}/edit", response_class=HTMLResponse)
async def post_edit_page(request: Request, post_id: int):
    return templates.TemplateResponse("post_form.html", {"request": request})

@app.get("/posts/{post_id}", response_class=HTMLResponse)
async def post_detail_page(request: Request, post_id: int):
    return templates.TemplateResponse("post_detail.html", {"request": request})

@app.get("/posts", response_class=HTMLResponse)
async def posts_page(request: Request):
    return templates.TemplateResponse("posts.html", {"request": request})

@app.get("/profile/edit", response_class=HTMLResponse)
async def profile_edit_page(request: Request):
    return templates.TemplateResponse("profile_edit.html", {"request": request})

@app.get("/password/edit", response_class=HTMLResponse)
async def password_edit_page(request: Request):
    return templates.TemplateResponse("password_edit.html", {"request": request})