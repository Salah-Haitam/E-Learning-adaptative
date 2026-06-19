import io
import uuid
from datetime import datetime
from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from fastapi.responses import FileResponse, StreamingResponse
from typing import List, Optional
from pypdf import PdfReader
from schemas.course_schema import CourseCreate, CourseUpdate, CourseResponse, ModuleCreate, ModuleUpdate, ModuleResponse
from services.firebase_service import firebase_service
from services.adaptive_service import get_adaptive_plan
from services.certificate_service import generate_certificate_pdf
from core.dependencies import get_current_user, require_role

router = APIRouter()

PASS_THRESHOLD = 70  # % required to validate a module's quiz

PDF_DIR = Path(__file__).resolve().parent.parent / "data" / "uploads" / "pdfs"
PDF_DIR.mkdir(parents=True, exist_ok=True)
MAX_PDF_SIZE = 20 * 1024 * 1024  # 20 MB
MAX_EXTRACTED_CHARS = 50_000  # cap text stored in Firestore (1 MB doc limit)


def _extract_pdf_text(content: bytes, max_chars: int = MAX_EXTRACTED_CHARS) -> str:
    """Extract plain text from PDF bytes. Returns empty string if extraction fails."""
    try:
        reader = PdfReader(io.BytesIO(content))
        chunks = []
        total = 0
        for page in reader.pages:
            text = page.extract_text() or ""
            chunks.append(text)
            total += len(text)
            if total >= max_chars:
                break
        return "\n\n".join(chunks).strip()[:max_chars]
    except Exception:
        return ""


def _validate_and_save_pdf(content: bytes, filename: str, module_id: str) -> tuple[str, str]:
    """Validate PDF bytes and save to disk. Returns (storage_name, original_filename)."""
    if len(content) > MAX_PDF_SIZE:
        raise HTTPException(status_code=413, detail=f"File too large (max {MAX_PDF_SIZE // 1024 // 1024} MB)")
    if not content.startswith(b"%PDF"):
        raise HTTPException(status_code=400, detail="File is not a valid PDF")

    safe_name = f"{module_id}_{uuid.uuid4().hex}.pdf"
    (PDF_DIR / safe_name).write_bytes(content)
    return safe_name, filename or "course.pdf"


def _extract_pdf_text(pdf_bytes: bytes) -> str:
    try:
        reader = PdfReader(io.BytesIO(pdf_bytes))
        text = "\n\n".join(page.extract_text() or "" for page in reader.pages)
        text = text.strip()
        return text[:MAX_EXTRACTED_CHARS] if text else ""
    except Exception:
        return ""


@router.get("/", response_model=List[CourseResponse])
def list_courses(current_user: dict = Depends(get_current_user)):
    return firebase_service.get_all_courses()


@router.get("/{course_id}", response_model=CourseResponse)
def get_course(course_id: str, current_user: dict = Depends(get_current_user)):
    course = firebase_service.get_course(course_id)
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    return course


@router.post("/", response_model=CourseResponse, status_code=status.HTTP_201_CREATED)
def create_course(data: CourseCreate, current_user: dict = Depends(require_role("formateur", "admin"))):
    course_data = data.model_dump()
    course_data["created_by"] = current_user["uid"]
    course_data["created_at"] = datetime.utcnow().isoformat()
    return firebase_service.create_course(course_data)


@router.put("/{course_id}", response_model=CourseResponse)
def update_course(course_id: str, data: CourseUpdate, current_user: dict = Depends(require_role("formateur", "admin"))):
    course = firebase_service.get_course(course_id)
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    update_data = {k: v for k, v in data.model_dump().items() if v is not None}
    firebase_service.update_course(course_id, update_data)
    return {**course, **update_data}


@router.delete("/{course_id}")
def delete_course(course_id: str, current_user: dict = Depends(require_role("formateur", "admin"))):
    firebase_service.delete_course(course_id)
    return {"message": "Course deleted"}


@router.get("/{course_id}/modules", response_model=List[ModuleResponse])
def list_modules(course_id: str, current_user: dict = Depends(get_current_user)):
    return firebase_service.get_modules(course_id)


@router.get("/{course_id}/adaptive")
def get_adaptive(course_id: str, current_user: dict = Depends(get_current_user)):
    """
    Return the adaptive plan for the current user on this course:
      - learner_level: debutant / intermediaire / avance
      - all_weeks:     every week in the course
      - effective_weeks: weeks the learner should follow
      - skipped_weeks: weeks the learner can skip given their level
    Formateurs / admins always get every week.
    """
    if not firebase_service.get_course(course_id):
        raise HTTPException(status_code=404, detail="Course not found")
    return get_adaptive_plan(current_user["uid"], course_id, current_user.get("role", "apprenant"))


@router.get("/{course_id}/certificate")
def get_or_issue_certificate(course_id: str, current_user: dict = Depends(get_current_user)):
    """
    Issue (or fetch) a completion certificate for the current user on this course.
    Requires every quiz on the *effective* weeks (adapted to the learner's level)
    to have a score >= PASS_THRESHOLD.
    """
    user_id = current_user["uid"]
    course = firebase_service.get_course(course_id)
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")

    plan = get_adaptive_plan(user_id, course_id, current_user.get("role", "apprenant"))
    modules = firebase_service.get_modules(course_id)
    effective_modules = [m for m in modules if m.get("week", 1) in plan["effective_weeks"]]
    if not effective_modules:
        raise HTTPException(status_code=400, detail="Aucun module à valider sur ce cours.")

    scores = []
    for m in effective_modules:
        result = firebase_service.get_quiz_result_for_module(user_id, m["id"])
        score = (result or {}).get("score")
        if score is None or score < PASS_THRESHOLD:
            raise HTTPException(
                status_code=400,
                detail=f"Validez tous les quiz de votre parcours (≥ {PASS_THRESHOLD}%) pour obtenir le certificat.",
            )
        scores.append(float(score))

    avg = round(sum(scores) / len(scores), 1)
    existing = firebase_service.get_certificate(user_id, course_id)
    if not existing:
        cert_data = {
            "user_id": user_id,
            "course_id": course_id,
            "course_title": course.get("title", "Cours"),
            "user_name": current_user.get("full_name") or current_user.get("email", ""),
            "learner_level": plan["learner_level"],
            "average_score": avg,
            "modules_validated": len(effective_modules),
            "issued_at": datetime.utcnow().isoformat(),
            "verification_code": uuid.uuid4().hex[:12].upper(),
        }
        firebase_service.save_certificate(user_id, course_id, cert_data)
        existing = cert_data

    return existing


@router.get("/{course_id}/certificate.pdf")
def download_certificate_pdf(course_id: str, current_user: dict = Depends(get_current_user)):
    """Stream a PDF version of the certificate (must have been issued first)."""
    user_id = current_user["uid"]
    cert = firebase_service.get_certificate(user_id, course_id)
    if not cert:
        raise HTTPException(status_code=404, detail="Certificat non émis. Validez d'abord tous les quiz.")

    pdf_bytes = generate_certificate_pdf(cert)
    filename = f"certificat_{cert.get('course_title', 'cours').replace(' ', '_')}.pdf"
    return StreamingResponse(
        io.BytesIO(pdf_bytes),
        media_type="application/pdf",
        headers={"Content-Disposition": f'inline; filename="{filename}"'},
    )


@router.post("/{course_id}/modules", response_model=ModuleResponse, status_code=status.HTTP_201_CREATED)
def create_module(course_id: str, data: ModuleCreate, current_user: dict = Depends(require_role("formateur", "admin"))):
    module_data = data.model_dump()
    module_data["course_id"] = course_id
    module_data["created_at"] = datetime.utcnow().isoformat()
    return firebase_service.create_module(course_id, module_data)


@router.post("/{course_id}/modules/from-pdf", response_model=ModuleResponse, status_code=status.HTTP_201_CREATED)
async def create_module_from_pdf(
    course_id: str,
    title: str = Form(...),
    order: int = Form(1),
    week: int = Form(1),
    estimated_minutes: int = Form(30),
    difficulty: str = Form("intermediaire"),
    file: UploadFile = File(...),
    current_user: dict = Depends(require_role("formateur", "admin")),
):
    """Create a module by uploading a PDF — extracts text automatically as content."""
    if not firebase_service.get_course(course_id):
        raise HTTPException(status_code=404, detail="Course not found")
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are accepted")

    content_bytes = await file.read()
    extracted_text = _extract_pdf_text(content_bytes)
    if not extracted_text:
        extracted_text = f"[Contenu PDF: {file.filename}]"  # fallback for image-only PDFs

    module_data = {
        "title": title,
        "content": extracted_text,
        "order": order,
        "week": week,
        "estimated_minutes": estimated_minutes,
        "difficulty": difficulty,
        "prerequisites": [],
        "tags": [],
        "video_url": None,
        "pdf_url": None,
        "course_id": course_id,
        "created_at": datetime.utcnow().isoformat(),
    }
    module = firebase_service.create_module(course_id, module_data)

    safe_name, original_name = _validate_and_save_pdf(content_bytes, file.filename, module["id"])
    pdf_url = f"/courses/{course_id}/modules/{module['id']}/pdf"
    firebase_service.update_module(course_id, module["id"], {
        "pdf_url": pdf_url,
        "pdf_filename": original_name,
        "pdf_storage_name": safe_name,
    })

    return {**module, "pdf_url": pdf_url, "pdf_filename": original_name}


@router.put("/{course_id}/modules/{module_id}")
def update_module(course_id: str, module_id: str, data: ModuleUpdate, current_user: dict = Depends(require_role("formateur", "admin"))):
    update_data = {k: v for k, v in data.model_dump().items() if v is not None}
    firebase_service.update_module(course_id, module_id, update_data)
    return {"message": "Module updated"}


@router.delete("/{course_id}/modules/{module_id}")
def delete_module(course_id: str, module_id: str, current_user: dict = Depends(require_role("formateur", "admin"))):
    firebase_service.delete_module(course_id, module_id)
    return {"message": "Module deleted"}


@router.post("/{course_id}/modules/{module_id}/pdf")
async def upload_module_pdf(
    course_id: str,
    module_id: str,
    file: UploadFile = File(...),
    current_user: dict = Depends(require_role("formateur", "admin")),
):
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are accepted")

    content = await file.read()
    safe_name, original_name = _validate_and_save_pdf(content, file.filename, module_id)

    extracted_text = _extract_pdf_text(content)
    pdf_url = f"/courses/{course_id}/modules/{module_id}/pdf"
    update_payload = {
        "pdf_url": pdf_url,
        "pdf_filename": original_name,
        "pdf_storage_name": safe_name,
    }
    if extracted_text:
        update_payload["content"] = extracted_text

    firebase_service.update_module(course_id, module_id, update_payload)
    return {"message": "PDF uploaded", "pdf_url": pdf_url, "filename": original_name}


@router.get("/{course_id}/modules/{module_id}/pdf")
def serve_module_pdf(course_id: str, module_id: str):
    modules = firebase_service.get_modules(course_id)
    module = next((m for m in modules if m.get("id") == module_id), None)
    if not module or not module.get("pdf_storage_name"):
        raise HTTPException(status_code=404, detail="PDF not found")

    file_path = PDF_DIR / module["pdf_storage_name"]
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="PDF file missing on disk")

    return FileResponse(
        path=str(file_path),
        media_type="application/pdf",
        filename=module.get("pdf_filename", "course.pdf"),
        headers={"Content-Disposition": f"inline; filename=\"{module.get('pdf_filename', 'course.pdf')}\""},
    )


@router.delete("/{course_id}/modules/{module_id}/pdf")
def delete_module_pdf(course_id: str, module_id: str, current_user: dict = Depends(require_role("formateur", "admin"))):
    modules = firebase_service.get_modules(course_id)
    module = next((m for m in modules if m.get("id") == module_id), None)
    if not module:
        raise HTTPException(status_code=404, detail="Module not found")

    storage_name = module.get("pdf_storage_name")
    if storage_name:
        file_path = PDF_DIR / storage_name
        if file_path.exists():
            file_path.unlink()

    firebase_service.update_module(course_id, module_id, {
        "pdf_url": None,
        "pdf_filename": None,
        "pdf_storage_name": None,
    })
    return {"message": "PDF deleted"}
