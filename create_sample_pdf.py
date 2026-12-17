
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer
)

from reportlab.lib.styles import ParagraphStyle


file_path = "data/documents/employee_handbook.pdf"

doc = SimpleDocTemplate(
    file_path,
    pagesize=A4
)

styles = getSampleStyleSheet()

title_style = ParagraphStyle(
    "TitleCustom",
    parent=styles["Title"],
    fontSize=24,
    alignment=TA_CENTER
)

heading_style = ParagraphStyle(
    "HeadingCustom",
    parent=styles["Heading1"],
    fontSize=18
)

subheading_style = ParagraphStyle(
    "SubheadingCustom",
    parent=styles["Heading2"],
    fontSize=14
)

body_style = ParagraphStyle(
    "BodyCustom",
    parent=styles["BodyText"],
    fontSize=11,
    leading=16
)

content = []

content.append(Paragraph("Employee Handbook", title_style))
content.append(Spacer(1, 20))

content.append(Paragraph("Leave Policy", heading_style))
content.append(Paragraph("Casual Leave", subheading_style))
content.append(Paragraph(
    "Employees are eligible for 12 days of casual leave per year. "
    "Leave requests must be submitted to the manager at least two days "
    "in advance.",
    body_style
))
content.append(Spacer(1, 15))

content.append(Paragraph("Sick Leave", subheading_style))
content.append(Paragraph(
    "Employees receive 12 days of sick leave per year. "
    "Employees should inform their manager when taking sick leave.",
    body_style
))
content.append(Spacer(1, 20))

content.append(Paragraph("Salary Policy", heading_style))
content.append(Paragraph("Salary Payment", subheading_style))
content.append(Paragraph(
    "Employees receive their salary monthly. "
    "The HR department manages salary-related records.",
    body_style
))

doc.build(content)

print("Sample PDF created:", file_path)
