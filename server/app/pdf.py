from io import BytesIO
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas


def generate_pdf(title: str, text: str) -> bytes:
    buffer = BytesIO()
    c = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter
    y = height - 72
    c.setFont("Times-Bold", 16)
    c.drawString(72, y, title[:80])
    y -= 24
    c.setFont("Times-Roman", 11)
    for line in text.split("\n"):
        for chunk in [line[i:i+90] for i in range(0, len(line), 90)]:
            if y < 72:
                c.showPage()
                y = height - 72
                c.setFont("Times-Roman", 11)
            c.drawString(72, y, chunk)
            y -= 14
    c.showPage()
    c.save()
    pdf = buffer.getvalue()
    buffer.close()
    return pdf
