from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.routing import APIRoute
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlmodel import Session
from starlette.middleware.cors import CORSMiddleware

from app.api.main import api_router
from app.core.config import settings
from app.core.db import engine, init_db

BASE_DIR = Path(__file__).parent
WEB_DIR = BASE_DIR / "web"
templates = Jinja2Templates(directory=str(WEB_DIR / "templates"))


def custom_generate_unique_id(route: APIRoute) -> str:
    tag = route.tags[0] if route.tags else "default"
    return f"{tag}-{route.name}"


@asynccontextmanager
async def lifespan(_app: FastAPI):
    with Session(engine) as session:
        init_db(session)
    yield


app = FastAPI(
    title=settings.PROJECT_NAME,
    description="API & Website Giảng viên cho ứng dụng thi TOEIC Reading (MSSV: 2386400042)",
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    generate_unique_id_function=custom_generate_unique_id,
    lifespan=lifespan,
)

allow_origins = ["*"] if settings.FRONTEND_HOST == "*" else [settings.FRONTEND_HOST]
app.add_middleware(
    CORSMiddleware,
    allow_origins=allow_origins,
    allow_credentials=settings.FRONTEND_HOST != "*",
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix=settings.API_V1_STR)
app.mount("/static", StaticFiles(directory=str(WEB_DIR / "static")), name="static")


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
def lecturer_portal(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={"tag_prefix": settings.TAG_PREFIX, "project_name": settings.PROJECT_NAME},
    )


@app.get("/student", response_class=HTMLResponse, include_in_schema=False)
def student_mobile_app(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="student.html",
        context={"tag_prefix": settings.TAG_PREFIX, "project_name": settings.PROJECT_NAME},
    )
