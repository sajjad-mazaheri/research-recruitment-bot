from fastapi import FastAPI, Depends, Request, UploadFile, File, Form
from fastapi.responses import HTMLResponse, RedirectResponse, StreamingResponse, PlainTextResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from app.core.db import Base, engine, SessionLocal
from app.core.config import settings
from app.models.participant import Participant, StatusEnum
from app.models.submission import Submission
from app.models.project_settings import ProjectSettings
from app.services.codegen import seed_pool
from app.services import storage
import io, csv, os

app = FastAPI(title="Study Admin/API")

# Init DB tables
Base.metadata.create_all(bind=engine)
# Seed codes pool on startup via lazy session
with SessionLocal() as db:
    seed_pool(db)
    # Ensure project settings row
    if not db.get(ProjectSettings, 1):
        ps = ProjectSettings(id=1, project_link=settings.PROJECT_LINK, enrollment_open=settings.ENROLLMENT_OPEN,
                             min_age=settings.MIN_AGE, max_age=settings.MAX_AGE)
        db.add(ps)
        db.commit()

app.mount("/storage/uploads", StaticFiles(directory="storage/uploads", html=True), name="uploads")
templates = Jinja2Templates(directory="app/templates")


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ---- Admin basic login (very simple) ----
def check_admin(request: Request):
    user = request.cookies.get("admin_user")
    if user == settings.ADMIN_BASIC_USER:
        return True
    return False

@app.get("/admin", response_class=HTMLResponse)
def admin_home(request: Request, db: Session = Depends(get_db)):
    if not check_admin(request):
        return RedirectResponse(url="/admin/login")
    total = db.query(Participant).count()
    completed = db.query(Participant).filter(Participant.status==StatusEnum.COMPLETED_AWAITING_REVIEW).count()
    paid = db.query(Participant).filter(Participant.status==StatusEnum.PAID).count()
    ps = db.get(ProjectSettings, 1)
    return templates.TemplateResponse("admin/index.html", {"request": request, "total": total, "completed": completed, "paid": paid, "ps": ps})

@app.get("/admin/login", response_class=HTMLResponse)
def admin_login_form(request: Request):
    return templates.TemplateResponse("admin/login.html", {"request": request})

@app.post("/admin/login")
def admin_login(request: Request, email: str = Form(...), password: str = Form(...)):
    if email == settings.ADMIN_BASIC_USER and password == settings.ADMIN_BASIC_PASS:
        resp = RedirectResponse(url="/admin", status_code=302)
        resp.set_cookie("admin_user", settings.ADMIN_BASIC_USER, httponly=True, samesite="lax")
        return resp
    return RedirectResponse(url="/admin/login", status_code=302)

@app.get("/admin/logout")
def admin_logout():
    resp = RedirectResponse(url="/admin/login", status_code=302)
    resp.delete_cookie("admin_user")
    return resp

@app.get("/admin/participants", response_class=HTMLResponse)
def admin_participants(request: Request, db: Session = Depends(get_db)):
    if not check_admin(request):
        return RedirectResponse(url="/admin/login")
    rows = db.query(Participant).order_by(Participant.id.desc()).limit(500).all()
    return templates.TemplateResponse("admin/participants.html", {"request": request, "rows": rows})

@app.get("/admin/settings", response_class=HTMLResponse)
def admin_settings_form(request: Request, db: Session = Depends(get_db)):
    if not check_admin(request):
        return RedirectResponse(url="/admin/login")
    ps = db.get(ProjectSettings, 1)
    return templates.TemplateResponse("admin/settings.html", {"request": request, "ps": ps})

@app.post("/admin/settings")
def admin_settings_save(request: Request, project_link: str = Form(...), enrollment_open: str = Form("true"), min_age: int = Form(18), max_age: int = Form(35), db: Session = Depends(get_db)):
    if not check_admin(request):
        return RedirectResponse(url="/admin/login")
    ps = db.get(ProjectSettings, 1)
    ps.project_link = project_link
    ps.enrollment_open = (enrollment_open.lower()=="true")
    ps.min_age = min_age
    ps.max_age = max_age
    db.add(ps); db.commit()
    return RedirectResponse(url="/admin", status_code=302)

@app.get("/admin/export/participants.csv")
def export_participants(db: Session = Depends(get_db)):
    output = io.StringIO()
    writer = csv.writer(output)

    # هدر CSV
    writer.writerow([
        "id", "telegram_id", "username", "code4", "status",
        "created_at", "file_link"
    ])

    base_url = "http://localhost:8000/storage/"

    for p in db.query(Participant).all():
        # گرفتن آخرین سابمیشن
        file_link = ""
        if p.submissions:
            sub = p.submissions[-1]   # آخرین سابمیشن
            if sub.file_path:
                file_link = base_url + sub.file_path

        writer.writerow([
            p.id,
            p.telegram_id,
            p.telegram_username,
            p.code4,
            p.status,
            p.created_at_utc,
            file_link
        ])

    output.seek(0)
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=participants.csv"}
    )

# Simple upload endpoint (used by bot)
@app.post("/api/upload")
async def api_upload(participant_id: int = Form(...), filename: str = Form(...), file: UploadFile = File(...), db: Session = Depends(get_db)):
    data = await file.read()
    path, size, sha = storage.save_bytes(data, filename_hint=f"participant_{participant_id}__{filename}")
    sub = Submission(participant_id=participant_id, file_path=path, file_size=size, mime=file.content_type, sha256=sha)
    db.add(sub); db.commit()
    return {"ok": True, "file_path": path, "size": size, "sha256": sha}

# Update participant status
@app.post("/admin/participants/{participant_id}/status")
def update_participant_status(request: Request, participant_id: int, status: str = Form(...), db: Session = Depends(get_db)):
    if not check_admin(request):
        return RedirectResponse(url="/admin/login")
    p = db.get(Participant, participant_id)
    if p:
        try:
            p.status = StatusEnum[status]
            db.add(p)
            db.commit()
        except KeyError:
            pass
    return RedirectResponse(url="/admin/participants", status_code=302)
