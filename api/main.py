"""ChillKaga unified API — humanizer, AI detection, plagiarism, instructor platform."""

from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from sqlalchemy.orm import Session

from api.auth import (
    create_access_token,
    get_current_user,
    hash_password,
    require_instructor,
    verify_password,
)
from api.database import get_db, init_db
from api.models import Assignment, Submission, User
from api.schemas import (
    AssignmentCreate,
    AssignmentOut,
    DetectRequest,
    DetectResponse,
    HumanizeRequest,
    HumanizeResponse,
    PlagiarismCheckRequest,
    PlagiarismCheckResponse,
    PdfDetectResponse,
    SubmissionCreate,
    SubmissionOut,
    TokenResponse,
    UserLogin,
    UserOut,
    UserRegister,
)
from api.services.analysis import (
    analysis_to_json,
    build_annotated_pdf,
    extract_pdf_text,
    run_detection,
    run_humanize,
    run_pdf_detection,
)
from api.services.plagiarism import build_corpus_from_submissions, check_plagiarism

APP_NAME = "ChillKaga API"
APP_DESCRIPTION = """
**ChillKaga** — academic integrity made simple.

- **Instructors**: assignments, submissions, AI scores, plagiarism reports
- **Students**: submit via assignment code
- **Tools**: AI detection, plagiarism check, text humanizer
"""


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db()
    yield


app = FastAPI(title=APP_NAME, version="1.1.0", description=APP_DESCRIPTION, lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health():
    return {"status": "ok", "product": "ChillKaga"}


def _run_full_analysis(text: str, assignment: Assignment, db: Session) -> tuple[dict, dict]:
    detection = run_detection(text)
    existing = db.query(Submission).filter(Submission.assignment_id == assignment.id).all()
    corpus = build_corpus_from_submissions(existing)
    plagiarism = check_plagiarism(text, corpus)
    return detection, plagiarism


# ── Auth ──────────────────────────────────────────────────────────────────────

@app.post("/auth/register", response_model=TokenResponse)
def register(body: UserRegister, db: Session = Depends(get_db)):
    if db.query(User).filter(User.email == body.email).first():
        raise HTTPException(status_code=400, detail="Email already registered")
    user = User(
        email=body.email,
        name=body.name,
        password_hash=hash_password(body.password),
        role=body.role,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    token = create_access_token(user.id)
    return {"access_token": token, "user": UserOut.model_validate(user)}


@app.post("/auth/login", response_model=TokenResponse)
def login(body: UserLogin, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == body.email).first()
    if not user or not verify_password(body.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    token = create_access_token(user.id)
    return {"access_token": token, "user": UserOut.model_validate(user)}


@app.get("/auth/me", response_model=UserOut)
def me(user: User = Depends(get_current_user)):
    return UserOut.model_validate(user)


# ── Assignments (instructor) ──────────────────────────────────────────────────

def _assignment_out(a: Assignment) -> AssignmentOut:
    return AssignmentOut(
        id=a.id,
        title=a.title,
        description=a.description,
        access_code=a.access_code,
        due_date=a.due_date,
        created_at=a.created_at,
        submission_count=len(a.submissions),
    )


@app.get("/assignments", response_model=list[AssignmentOut])
def list_assignments(
    user: User = Depends(require_instructor),
    db: Session = Depends(get_db),
):
    rows = db.query(Assignment).filter(Assignment.instructor_id == user.id).order_by(Assignment.created_at.desc()).all()
    return [_assignment_out(a) for a in rows]


@app.post("/assignments", response_model=AssignmentOut)
def create_assignment(
    body: AssignmentCreate,
    user: User = Depends(require_instructor),
    db: Session = Depends(get_db),
):
    assignment = Assignment(
        instructor_id=user.id,
        title=body.title,
        description=body.description,
        due_date=body.due_date,
    )
    db.add(assignment)
    db.commit()
    db.refresh(assignment)
    return _assignment_out(assignment)


@app.get("/assignments/{assignment_id}", response_model=AssignmentOut)
def get_assignment(
    assignment_id: int,
    user: User = Depends(require_instructor),
    db: Session = Depends(get_db),
):
    assignment = db.get(Assignment, assignment_id)
    if not assignment or assignment.instructor_id != user.id:
        raise HTTPException(status_code=404, detail="Assignment not found")
    return _assignment_out(assignment)


@app.get("/assignments/by-code/{access_code}", response_model=AssignmentOut)
def get_assignment_by_code(access_code: str, db: Session = Depends(get_db)):
    assignment = db.query(Assignment).filter(Assignment.access_code == access_code.upper()).first()
    if not assignment:
        raise HTTPException(status_code=404, detail="Invalid assignment code")
    return _assignment_out(assignment)


# ── Submissions ───────────────────────────────────────────────────────────────

def _submission_out(s: Submission) -> SubmissionOut:
    preview = s.content_text[:280] + ("…" if len(s.content_text) > 280 else "")
    return SubmissionOut(
        id=s.id,
        assignment_id=s.assignment_id,
        student_name=s.student_name,
        student_email=s.student_email,
        ai_score=s.ai_score,
        plagiarism_score=getattr(s, "plagiarism_score", 0.0) or 0.0,
        analysis_json=s.analysis_json,
        plagiarism_json=getattr(s, "plagiarism_json", "{}") or "{}",
        status=s.status,
        created_at=s.created_at,
        content_preview=preview,
    )


@app.get("/assignments/{assignment_id}/submissions", response_model=list[SubmissionOut])
def list_submissions(
    assignment_id: int,
    user: User = Depends(require_instructor),
    db: Session = Depends(get_db),
):
    assignment = db.get(Assignment, assignment_id)
    if not assignment or assignment.instructor_id != user.id:
        raise HTTPException(status_code=404, detail="Assignment not found")
    return [_submission_out(s) for s in assignment.submissions]


@app.post("/submit/{access_code}", response_model=SubmissionOut)
def submit_text(
    access_code: str,
    body: SubmissionCreate,
    db: Session = Depends(get_db),
):
    assignment = db.query(Assignment).filter(Assignment.access_code == access_code.upper()).first()
    if not assignment:
        raise HTTPException(status_code=404, detail="Invalid assignment code")

    detection, plagiarism = _run_full_analysis(body.text, assignment, db)
    submission = Submission(
        assignment_id=assignment.id,
        student_name=body.student_name,
        student_email=body.student_email,
        content_text=body.text,
        ai_score=detection["ai_score"],
        plagiarism_score=plagiarism["plagiarism_score"],
        analysis_json=analysis_to_json(detection),
        plagiarism_json=analysis_to_json(plagiarism),
    )
    db.add(submission)
    db.commit()
    db.refresh(submission)
    return _submission_out(submission)


@app.post("/submit/{access_code}/pdf", response_model=SubmissionOut)
async def submit_pdf(
    access_code: str,
    student_name: str = Form(...),
    student_email: str = Form(""),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    assignment = db.query(Assignment).filter(Assignment.access_code == access_code.upper()).first()
    if not assignment:
        raise HTTPException(status_code=404, detail="Invalid assignment code")

    pdf_bytes = await file.read()
    text = extract_pdf_text(pdf_bytes)
    if not text.strip():
        raise HTTPException(status_code=400, detail="Could not extract text from PDF")

    detection, plagiarism = _run_full_analysis(text, assignment, db)
    submission = Submission(
        assignment_id=assignment.id,
        student_name=student_name,
        student_email=student_email,
        content_text=text,
        original_filename=file.filename or "upload.pdf",
        ai_score=detection["ai_score"],
        plagiarism_score=plagiarism["plagiarism_score"],
        analysis_json=analysis_to_json(detection),
        plagiarism_json=analysis_to_json(plagiarism),
    )
    db.add(submission)
    db.commit()
    db.refresh(submission)
    return _submission_out(submission)


# ── Analysis tools ────────────────────────────────────────────────────────────

@app.post("/humanize", response_model=HumanizeResponse)
def humanize(req: HumanizeRequest):
    if not req.text.strip():
        raise HTTPException(status_code=400, detail="Text must not be empty")
    return run_humanize(req.text, req.p_syn, req.p_trans, req.preserve_linebreaks)


@app.post("/detect", response_model=DetectResponse)
def detect(req: DetectRequest):
    if not req.text.strip():
        raise HTTPException(status_code=400, detail="Text must not be empty")
    result = run_detection(req.text)
    return DetectResponse(
        ai_score=result["ai_score"],
        percentages=result["percentages"],
        sentence_count=result["sentence_count"],
    )


@app.post("/plagiarism/check", response_model=PlagiarismCheckResponse)
def plagiarism_check(req: PlagiarismCheckRequest, db: Session = Depends(get_db)):
    if not req.text.strip():
        raise HTTPException(status_code=400, detail="Text must not be empty")

    corpus = []
    if req.assignment_id:
        rows = db.query(Submission).filter(Submission.assignment_id == req.assignment_id).all()
        corpus = build_corpus_from_submissions(rows)

    result = check_plagiarism(req.text, corpus)
    return PlagiarismCheckResponse(
        plagiarism_score=result["plagiarism_score"],
        matches=result["matches"],
        flagged=result["flagged"],
        match_count=result.get("match_count", 0),
    )


# ── Standalone tools (ChillKaga web) ──────────────────────────────────────────

@app.post("/tools/pdf/analyze", response_model=PdfDetectResponse)
async def analyze_pdf(file: UploadFile = File(...)):
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Upload a PDF file")
    pdf_bytes = await file.read()
    try:
        result = run_pdf_detection(pdf_bytes)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    return PdfDetectResponse(
        ai_score=result["ai_score"],
        percentages=result["percentages"],
        sentence_count=result["sentence_count"],
        word_count=result["word_count"],
        extracted_preview=result["extracted_preview"],
    )


@app.post("/tools/pdf/annotated")
async def download_annotated_pdf(file: UploadFile = File(...)):
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Upload a PDF file")
    pdf_bytes = await file.read()
    try:
        result = run_pdf_detection(pdf_bytes)
        annotated = build_annotated_pdf(pdf_bytes, result["classification_map"])
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    return Response(
        content=annotated,
        media_type="application/pdf",
        headers={"Content-Disposition": 'attachment; filename="chillkaga_annotated.pdf"'},
    )
