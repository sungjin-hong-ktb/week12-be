# 아무 말 대잔치 - Backend

FastAPI를 사용한 커뮤니티 플랫폼 백엔드 API

## Technology Stack

![FastAPI](https://img.shields.io/badge/FastAPI-0.120.0-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.13+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-3-003B57?style=for-the-badge&logo=sqlite&logoColor=white)

- **SQLAlchemy 2.0.44** - ORM
- **Alembic 1.17.2** - 데이터베이스 마이그레이션
- **Pydantic 2.12.5** - 데이터 검증
- **Uvicorn 0.34.0** - ASGI 서버
- **Argon2** - 비밀번호 해싱

## Project Structure

```
backend/
├── app/
│   ├── controllers/        # 비즈니스 로직 (OOP)
│   │   ├── auth_controller.py
│   │   ├── user_controller.py
│   │   ├── post_controller.py
│   │   └── comment_controller.py
│   │
│   ├── models/             # 데이터베이스 모델
│   │   ├── user_model.py
│   │   ├── post_model.py
│   │   ├── comment_model.py
│   │   └── like_model.py
│   │
│   ├── routers/            # API 엔드포인트
│   │   ├── auth_router.py
│   │   ├── user_router.py
│   │   ├── post_router.py
│   │   ├── comment_router.py
│   │   └── file_router.py
│   │
│   ├── schemas/            # Pydantic 스키마
│   │   ├── auth_schema.py
│   │   ├── user_schema.py
│   │   ├── post_schema.py
│   │   └── comment_schema.py
│   │
│   ├── utils/              # 유틸리티 함수
│   │   ├── security.py     # 비밀번호 해싱/검증
│   │   └── db_utils.py     # DB 트랜잭션 헬퍼
│   │
│   ├── database.py         # DB 연결 설정
│   ├── dependencies.py     # 의존성 주입 (현재 사용자 등)
│   └── exceptions.py       # 커스텀 예외
│
├── alembic/                # DB 마이그레이션 파일
├── alembic.ini             # Alembic 설정
├── main.py                 # 애플리케이션 진입점
└── requirements.txt        # 의존성 패키지
```

## Core Features Implemented

### User 
**기능:**
- 회원가입 (이메일, 닉네임, 비밀번호, 프로필 이미지)
- 로그인 (OAuth2 표준 폼 방식)
- 로그아웃
- 회원 조회 (목록, 상세)
- 회원정보 수정 (닉네임, 프로필 이미지)
- 비밀번호 변경
- 회원 탈퇴

**검증:**
- 이메일: 형식 검증, 중복 확인
- 닉네임: 1~10자, 중복 확인
- 비밀번호: 8~20자, 대문자/소문자/숫자/특수문자 각 1개 이상
- 비밀번호 해싱: Argon2 알고리즘

**엔드포인트:**
```
POST   /api/users/              # 회원가입
GET    /api/users/              # 전체 회원 조회
GET    /api/users/{user_id}     # 회원 상세 조회
PUT    /api/users/{user_id}     # 회원정보 수정
DELETE /api/users/{user_id}     # 회원 탈퇴
```

### Authentication
**기능:**
- OAuth2 표준 폼 방식 로그인
- 토큰 기반 세션 관리
- 비밀번호 암호화 (Argon2)
- 세션 무효화 (로그아웃)

**엔드포인트:**
```
POST   /auth/login     # 로그인
POST   /auth/logout    # 로그아웃
```

### Posts
**기능:**
- 게시글 작성 (제목, 내용, 이미지)
- 게시글 목록 조회 (최신순 정렬, 댓글 개수 포함)
- 게시글 상세 조회 (댓글 목록 포함, 조회수 자동 증가)
- 게시글 수정 (작성자만 가능)
- 게시글 삭제 (작성자만 가능)
- 좋아요 기능

**권한:**
- Header `X-User-ID`로 작성자 확인
- 수정/삭제는 작성자만 가능

**엔드포인트:**
```
POST   /posts/                     # 게시글 작성
GET    /posts/                     # 게시글 목록
GET    /posts/{post_id}            # 게시글 상세
PUT    /posts/{post_id}            # 게시글 수정
DELETE /posts/{post_id}            # 게시글 삭제
GET    /posts/{post_id}/comments  # 댓글 목록
POST   /posts/{post_id}/comments  # 댓글 작성
```

### Comments
**기능:**
- 댓글 작성
- 댓글 목록 조회 (작성순)
- 댓글 수정 (작성자만 가능)
- 댓글 삭제 (작성자만 가능)

**엔드포인트:**
```
GET    /comments/{comment_id}   # 댓글 조회
PUT    /comments/{comment_id}   # 댓글 수정
DELETE /comments/{comment_id}   # 댓글 삭제
```

### File Upload
**기능:**
- 프로필 이미지 업로드
- 게시글 이미지 업로드
- 파일 크기 제한: 4MB
- 저장 경로: `/uploads`

## Database Design

### ERD (Entity Relationship Diagram)

```mermaid
classDiagram
    direction LR

    class Users {
        Integer id PK
        String email UK
        String nickname UK
        String hashed_password
        String profile_image
    }

    class Posts {
        Integer id PK
        String title
        Text content
        String image_url
        DateTime created_at
        DateTime updated_at
        Integer view_count
        Integer like_count
        Integer author_id FK
    }

    class Comments {
        Integer id PK
        Text content
        DateTime created_at
        DateTime updated_at
        Integer post_id FK
        Integer author_id FK
    }

    class PostLikes {
        Integer id PK
        Integer user_id FK
        Integer post_id FK
    }

    Users --> Posts : writes
    Users --> Comments : writes
    Posts --> Comments : has
    Posts --> PostLikes : liked by
    Users --> PostLikes : likes
```

### Users
| 컬럼 | 타입 | 제약 조건 |
|------|------|----------|
| id | Integer | PK |
| email | String | UNIQUE, NOT NULL |
| nickname | String | UNIQUE, NOT NULL |
| hashed_password | String | NOT NULL |
| profile_image | String | NULL |

### Posts
| 컬럼 | 타입 | 제약 조건 |
|------|------|----------|
| id | Integer | PK |
| title | String(100) | NOT NULL |
| content | Text | NOT NULL |
| image_url | String(500) | NULL |
| created_at | DateTime | NOT NULL |
| updated_at | DateTime | NOT NULL |
| view_count | Integer | DEFAULT 0 |
| like_count | Integer | DEFAULT 0 |
| author_id | Integer | FK (Users) |

### Comments
| 컬럼 | 타입 | 제약 조건 |
|------|------|----------|
| id | Integer | PK |
| content | Text | NOT NULL |
| created_at | DateTime | NOT NULL |
| updated_at | DateTime | NOT NULL |
| post_id | Integer | FK (Posts) |
| author_id | Integer | FK (Users) |

### 외래키 관계 (CASCADE DELETE)
- **User 삭제** → 관련 Post 삭제 → 관련 Comment 삭제
- **Post 삭제** → 관련 Comment 삭제

---

## Architecture

### 계층 구조
```
Router → Controller → Model
```

- **Router**: API 엔드포인트 정의 및 요청/응답 처리
- **Controller**: 비즈니스 로직 처리 (OOP 기반)
- **Model**: 데이터베이스 모델 정의

### 주요 특징
- **OOP 기반**: 모든 컨트롤러를 클래스로 구현
- **의존성 주입**: FastAPI Depends를 통한 DB 세션 관리
- **RESTful API**: 리소스 간 계층적 관계를 URL로 표현 (`/posts/{id}/comments`)
- **트랜잭션 관리**: DB 트랜잭션 헬퍼 함수 활용

---

## Exception Handling

### 커스텀 예외 클래스
| 예외 클래스 | 상태 코드 | 설명 |
|------------|----------|------|
| `NotFoundException` | 404 | 리소스 없음 |
| `AlreadyExistsException` | 409 | 중복 리소스 (이메일/닉네임) |
| `UnauthorizedException` | 401 | 인증 실패 |
| `ForbiddenException` | 403 | 권한 없음 (작성자 불일치) |
| `InvalidDataException` | 400 | 유효하지 않은 데이터 |
| `DatabaseException` | 500 | 데이터베이스 오류 |

### HTTP 상태 코드
| 코드 | 설명 | 사용 예시 |
|------|------|----------|
| 200 | 조회/수정 성공 | GET, PUT |
| 201 | 생성 성공 | POST (회원가입, 게시글 작성) |
| 204 | 삭제 성공 | DELETE |
| 400 | 잘못된 요청 | 유효성 검증 실패 |
| 401 | 인증 필요 | 로그인 필요 |
| 403 | 권한 없음 | 작성자 불일치 |
| 404 | 리소스 없음 | 존재하지 않는 ID |
| 409 | 리소스 충돌 | 이메일/닉네임 중복 |
| 422 | 검증 실패 | Pydantic 검증 실패 |
| 500 | 서버 오류 | DB 오류 |

### 에러 응답 형식
```json
{
  "error": "NotFoundException",
  "message": "리소스를 찾을 수 없습니다",
  "path": "/api/users/999"
}
```

## Installation

### 1. 가상환경 생성 및 활성화

```bash
# venv 사용
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# 또는 conda 사용
conda create -n community python=3.13
conda activate community
```

### 2. 패키지 설치

```bash
pip install -r requirements.txt
```

### 3. 데이터베이스 마이그레이션

```bash
alembic upgrade head
```

### 4. 서버 실행

```bash
uvicorn main:app --reload
```

### 5. API 문서 확인

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

---

## API Documentation

- **Swagger UI** (`/docs`): 모든 엔드포인트 테스트 가능
- **ReDoc** (`/redoc`): 읽기 쉬운 문서 형식


## Security

### 비밀번호 보안
- **Argon2** 알고리즘 사용
- Salt 자동 생성
- 해시 강도 조절 가능

### 인증
- OAuth2 표준 폼 방식
- 토큰 기반 세션 관리
- HTTPS 권장 (프로덕션 환경)

### 권한 관리
- Header `X-User-ID`로 사용자 식별
- 작성자 확인 후 수정/삭제 허용
- Forbidden Exception 발생
