"""
Generates a course-completion certificate as a PDF using reportlab.
The output is a single A4 landscape page with decorative borders, the
learner's name, the course title, the issue date and a verification code.
"""
import io
from datetime import datetime
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.colors import HexColor
from reportlab.lib.units import cm
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont


NAVY = HexColor("#1a2d5c")
BLUE = HexColor("#4fa3ff")
GOLD = HexColor("#c9a13b")
GREY = HexColor("#666666")
DARK = HexColor("#0f172a")


_LEVEL_LABEL = {
    "debutant": "Débutant",
    "intermediaire": "Intermédiaire",
    "avance": "Avancé",
}


def _format_date(iso_str: str) -> str:
    try:
        dt = datetime.fromisoformat(iso_str.replace("Z", "+00:00"))
        return dt.strftime("%d/%m/%Y")
    except Exception:
        return datetime.utcnow().strftime("%d/%m/%Y")


def generate_certificate_pdf(cert: dict) -> bytes:
    """Return the certificate PDF as raw bytes."""
    buf = io.BytesIO()
    width, height = landscape(A4)
    c = canvas.Canvas(buf, pagesize=landscape(A4))

    # ── Outer decorative frame ────────────────────────────
    c.setStrokeColor(NAVY)
    c.setLineWidth(6)
    c.rect(0.8 * cm, 0.8 * cm, width - 1.6 * cm, height - 1.6 * cm)

    c.setStrokeColor(BLUE)
    c.setLineWidth(1.5)
    c.rect(1.2 * cm, 1.2 * cm, width - 2.4 * cm, height - 2.4 * cm)

    # ── Top brand bar ─────────────────────────────────────
    c.setFillColor(NAVY)
    c.rect(1.2 * cm, height - 3.2 * cm, width - 2.4 * cm, 1.6 * cm, fill=1, stroke=0)
    c.setFillColor(HexColor("#ffffff"))
    c.setFont("Helvetica-Bold", 20)
    c.drawCentredString(width / 2, height - 2.3 * cm, "EduAI — Plateforme E-Learning Adaptative")

    # ── Title ─────────────────────────────────────────────
    c.setFillColor(NAVY)
    c.setFont("Helvetica-Bold", 36)
    c.drawCentredString(width / 2, height - 5.2 * cm, "Certificat de Réussite")

    c.setFillColor(GOLD)
    c.setLineWidth(2)
    c.line(width / 2 - 4 * cm, height - 5.6 * cm, width / 2 + 4 * cm, height - 5.6 * cm)

    # ── Body text ─────────────────────────────────────────
    c.setFillColor(DARK)
    c.setFont("Helvetica", 14)
    c.drawCentredString(width / 2, height - 6.8 * cm, "Le présent certificat atteste que")

    c.setFillColor(NAVY)
    c.setFont("Helvetica-Bold", 28)
    c.drawCentredString(width / 2, height - 8.1 * cm, cert.get("user_name", "—"))

    c.setFillColor(DARK)
    c.setFont("Helvetica", 14)
    c.drawCentredString(width / 2, height - 9.3 * cm, "a validé avec succès le cours")

    c.setFillColor(BLUE)
    c.setFont("Helvetica-Bold", 20)
    c.drawCentredString(width / 2, height - 10.5 * cm, cert.get("course_title", "—"))

    # ── Metrics row ───────────────────────────────────────
    level_label = _LEVEL_LABEL.get(cert.get("learner_level", "debutant"), "Débutant")
    avg = cert.get("average_score", 0)
    modules = cert.get("modules_validated", 0)

    c.setFillColor(GREY)
    c.setFont("Helvetica", 11)
    metrics = f"Niveau : {level_label}      •      Score moyen : {avg} %      •      Modules validés : {modules}"
    c.drawCentredString(width / 2, height - 12.0 * cm, metrics)

    # ── Footer: date + code ───────────────────────────────
    issued = _format_date(cert.get("issued_at", ""))
    code = cert.get("verification_code", "—")

    c.setFillColor(DARK)
    c.setFont("Helvetica-Bold", 11)
    c.drawString(2.5 * cm, 2.3 * cm, f"Délivré le : {issued}")
    c.drawRightString(width - 2.5 * cm, 2.3 * cm, f"Code de vérification : {code}")

    c.setFillColor(GREY)
    c.setFont("Helvetica-Oblique", 9)
    c.drawCentredString(
        width / 2, 1.6 * cm,
        "Document généré électroniquement par la plateforme EduAI — vérifiable via le code ci-dessus.",
    )

    c.showPage()
    c.save()
    return buf.getvalue()
