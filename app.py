"""Single-user, single-process local web app. No cloud endpoints."""

from time import perf_counter
from uuid import uuid4
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from starlette.middleware.trustedhost import TrustedHostMiddleware
from starlette.concurrency import run_in_threadpool
from examguard import local
from examguard.engine import Engine
from examguard.document import ROOT, DEMO

app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
app.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost", "testserver"])
app.mount("/web", StaticFiles(directory=ROOT / "web"), name="web")
active = None


def load(data, name):
    global active
    document = Engine(data, name)
    document.meta["id"] = uuid4().hex
    active = document
    return document.meta


def demo():
    if not DEMO.exists():
        raise ValueError("Run python setup_demo.py first, or open your own text PDF.")
    return load(DEMO.read_bytes(), "Mumbai University · Computer Engineering")


if DEMO.exists():
    demo()


@app.middleware("http")
async def safety(request, call_next):
    if request.method == "POST" and request.headers.get("x-examguard") != "local":
        return JSONResponse({"detail": "Open the local app to perform this action."}, 403)
    response = await call_next(request)
    response.headers["Cache-Control"] = "no-store"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; object-src 'none'; frame-ancestors 'none'; base-uri 'none'"
    )
    return response


@app.exception_handler(ValueError)
async def invalid(request, exc):
    return JSONResponse({"detail": str(exc)}, 400)


@app.exception_handler(local.ModelError)
async def unavailable(request, exc):
    return JSONResponse({"detail": str(exc)}, 503)


@app.get("/")
def home():
    return FileResponse(ROOT / "web" / "index.html")


@app.get("/state")
def state():
    doc = active
    return {"document": doc.meta if doc else None, "models": local.status()}


@app.post("/demo")
def reset():
    return demo()


@app.post("/upload")
async def upload(request: Request):
    buf = bytearray()
    async for piece in request.stream():
        buf.extend(piece)
        if len(buf) > 20 * 1024**2:
            raise ValueError("Use a PDF under 20 MB.")
    return await run_in_threadpool(
        load, bytes(buf), request.query_params.get("name", "Syllabus.pdf")[:130]
    )


def current(doc_id):
    doc = active
    if not doc or doc_id != doc.meta["id"]:
        raise HTTPException(409, "The syllabus changed. Reload this tab to continue.")
    return doc


@app.get("/page/{doc_id}/{page}")
def view_page(doc_id: str, page: int):
    import pymupdf

    doc = current(doc_id)
    if not 1 <= page <= doc.meta["pages"]:
        raise ValueError("Invalid page.")
    with pymupdf.open(stream=doc.data, filetype="pdf") as pdf:
        p = pdf[page - 1]
        zoom = min(2, 1900 / max(p.rect.width, p.rect.height, 1))
        png = p.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom)).tobytes("png")
    return Response(png, media_type="image/png")


class Query(BaseModel):
    id: str
    question: str = Field(min_length=1, max_length=900)
    course: str = ""
    method: str = "hybrid"
    ai: bool = True
    focus: str = Field(default="", max_length=120)


@app.post("/run/{action}")
def run(action: str, body: Query):
    doc = current(body.id)
    start = perf_counter()
    args = (body.question.strip(), body.method, body.course)
    if not args[0]:
        raise ValueError("Enter a question.")
    if action == "ask":
        result = doc.ask(*args, body.ai)
    elif action == "audit":
        result = doc.audit(*args)
    elif action == "correct":
        result = doc.correct(*args, body.focus)
    else:
        raise HTTPException(404, "Unknown action.")
    return dict(result, seconds=round(perf_counter() - start, 2))


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8765, access_log=False)
