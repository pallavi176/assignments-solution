from fastapi import FastAPI, Request, Form, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
import uvicorn

from .db import init_db, create_assignment, list_assignments, get_assignment, update_assignment_with_feedback, search_by_substring
from .llm import generate_feedback, embed_text, cosine_sim

app = FastAPI(title="Assignment Feedback Service")
templates = Jinja2Templates(directory="templates")


@app.on_event("startup")
def on_startup():
    init_db()


@app.get("/", response_class=HTMLResponse)
def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.post("/submit")
def submit(request: Request, title: str = Form(...), student: str = Form(...), content: str = Form(...)):
    # create embedding optionally
    emb = embed_text(content)
    emb_json = None
    try:
        import json

        emb_json = json.dumps(emb)
    except Exception:
        emb_json = None

    a = create_assignment(title=title, student=student, content=content, embedding=emb_json)
    # generate feedback synchronously for now
    feedback = generate_feedback(title, student, content)
    update_assignment_with_feedback(a.id, feedback, embedding=emb_json)
    return RedirectResponse(url=f"/assignment/{a.id}", status_code=303)


@app.get("/assignments", response_class=HTMLResponse)
def assignments_list(request: Request):
    items = list_assignments()
    return templates.TemplateResponse("list.html", {"request": request, "items": items})


@app.get("/assignment/{aid}", response_class=HTMLResponse)
def assignment_view(request: Request, aid: int):
    a = get_assignment(aid)
    if not a:
        raise HTTPException(status_code=404, detail="Not found")
    return templates.TemplateResponse("assignment.html", {"request": request, "a": a})


@app.get("/search", response_class=HTMLResponse)
def search(request: Request, q: str = None):
    if not q:
        return templates.TemplateResponse("list.html", {"request": request, "items": []})
    # naive search: substring first
    results = search_by_substring(q)
    return templates.TemplateResponse("list.html", {"request": request, "items": results, "query": q})


if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
