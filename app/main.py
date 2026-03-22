from pathlib import Path

from fastapi import Depends, FastAPI, HTTPException, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.openapi.docs import (
    get_swagger_ui_html,
    get_swagger_ui_oauth2_redirect_html,
)
from fastapi.responses import HTMLResponse
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from fastapi.staticfiles import StaticFiles

from .database import Base, engine
from .routers import guides as guides_router
from .routers import llm as llm_router
from .routers import statistics as statistics_router
from .routers import upload as upload_router

Base.metadata.create_all(bind=engine)

GUIDES_STATIC = Path(__file__).resolve().parent / "assets" / "guides"
GUIDES_STATIC.mkdir(parents=True, exist_ok=True)

app = FastAPI(
    title="Microplastics Precheck API",
    docs_url=None,
    redoc_url=None,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5173",
        "http://localhost:5173",
        "http://127.0.0.1:3000",
        "http://localhost:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(upload_router.router)
app.include_router(statistics_router.router)
app.include_router(llm_router.router)
app.include_router(guides_router.router)

app.mount(
    "/static/guides",
    StaticFiles(directory=str(GUIDES_STATIC)),
    name="guides_static",
)

security = HTTPBasic()
DOC_USERNAME = "EHBT"
DOC_PASSWORD = "860304"


def _verify_docs_credentials(credentials: HTTPBasicCredentials = Depends(security)) -> None:
    correct = credentials.username == DOC_USERNAME and credentials.password == DOC_PASSWORD
    if not correct:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Unauthorized",
            headers={"WWW-Authenticate": "Basic"},
        )


@app.get("/docs", include_in_schema=False)
def custom_swagger_ui(credentials: HTTPBasicCredentials = Depends(security)):
    _verify_docs_credentials(credentials)
    return get_swagger_ui_html(
        openapi_url="/openapi.json",
        title="Microplastics Precheck API - Docs",
        oauth2_redirect_url=app.swagger_ui_oauth2_redirect_url,
    )


@app.get(app.swagger_ui_oauth2_redirect_url, include_in_schema=False)
def swagger_ui_redirect(credentials: HTTPBasicCredentials = Depends(security)):
    _verify_docs_credentials(credentials)
    return get_swagger_ui_oauth2_redirect_html()


@app.get("/openapi.json", include_in_schema=False)
def protected_openapi(
    request: Request,
    credentials: HTTPBasicCredentials = Depends(security),
):
    _verify_docs_credentials(credentials)
    return app.openapi()


@app.get("/upload", response_class=HTMLResponse)
def upload_page() -> str:
    return """
<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <title>微塑料数据上传</title>
  <style>
    body { font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; margin: 24px; }
    h1 { font-size: 20px; margin-bottom: 16px; }
    .field { margin-bottom: 12px; }
    label { display: block; font-weight: 600; margin-bottom: 4px; }
    input[type="text"] { width: 400px; padding: 6px 8px; }
    input[type="file"] { padding: 4px 0; }
    button { padding: 6px 12px; margin-left: 8px; cursor: pointer; }
    .note { font-size: 12px; color: #555; }
    .row { display: flex; align-items: center; gap: 8px; }
  </style>
</head>
<body>
  <h1>微塑料数据上传</h1>
  <p class="note">完整界面请使用 <code>app/frontend/</code>（Vite）。统计模板：<a href="/api/templates/statistics">statistics_template_v1.csv</a></p>
  <form id="upload-form" action="/api/upload-microplastics" method="post" enctype="multipart/form-data">
    <div class="field">
      <label for="title">数据集标题（可选）</label>
      <input type="text" id="title" name="title" placeholder="例如：东海表层海水微塑料监测" />
    </div>
    <div class="field">
      <label for="doi">论文 DOI（可选）</label>
      <input type="text" id="doi" name="doi" placeholder="例如：10.1234/abcd.2025.001" />
    </div>
    <div class="field">
      <label for="project_id">项目/课题编号（可选）</label>
      <input type="text" id="project_id" name="project_id" placeholder="例如：NSFC-XXXX" />
    </div>
    <div class="field">
      <label for="existing_accession">已有数据集 ID（可选，用于创建新版本）</label>
      <input type="text" id="existing_accession" name="existing_accession" placeholder="例如：MPD000001，如不填则自动生成新 ID" />
    </div>

    <div class="field">
      <label>Metadata CSV 文件（metadata_template_v1.csv）</label>
      <div class="row">
        <input type="file" id="metadata_file" name="metadata_file" accept=".csv" required />
        <button type="button" onclick="window.location.href='/api/templates/metadata'">
          下载 Metadata 模板
        </button>
      </div>
      <div class="note">请使用平台提供的模板填写采样点信息。</div>
    </div>

    <div class="field">
      <label>Microplastics CSV 文件（microplastics_template_v1.csv）</label>
      <div class="row">
        <input type="file" id="microplastics_file" name="microplastics_file" accept=".csv" required />
        <button type="button" onclick="window.location.href='/api/templates/microplastics'">
          下载 Microplastics 模板
        </button>
      </div>
      <div class="note">每行一条微塑料记录，字段须与模板表头一致。</div>
    </div>

    <div class="field">
      <button type="submit">提交上传</button>
    </div>
  </form>
</body>
</html>
    """
