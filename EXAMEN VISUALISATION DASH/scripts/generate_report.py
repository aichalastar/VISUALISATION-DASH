from reportlab.pdfgen import canvas

def create_pdf():

    c=canvas.Canvas("banking_report.pdf")

    c.drawString(100,750,"Banking Dashboard Report")

    c.drawString(100,720,"Generated from Dash Application")

    c.save()