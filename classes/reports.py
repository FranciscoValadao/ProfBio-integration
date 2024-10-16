import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), os.path.pardir)))

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
from datetime import datetime

class ReportPDF:
    def __init__(self):
        self.subtitle_created = {}
        self.pdf_name = f"execution_report_{datetime.now().strftime('%d%m%Y_%H%M')}.pdf"
        self.canvas = canvas.Canvas(self.pdf_name, pagesize=A4)
        self.width, self.height = A4
        self.y_position = self.height - 50  # Initial position on the Y axis
        # Registering Arial fonts
        pdfmetrics.registerFont(TTFont('Arial', 'Arial.ttf'))
        pdfmetrics.registerFont(TTFont('Arial-Bold', 'Arial.ttf'))

    def create_title(self):
        self.canvas.setFont("Arial-Bold", 14)
        current_date = datetime.now().strftime("%d/%m/%Y - %H:%M")
        title = f"Execution Report of the Integration between OJS and DSPACE - {current_date}"
        # Center the title
        text_width = self.canvas.stringWidth(title, "Arial-Bold", 14)
        self.canvas.drawString((self.width - text_width) / 2, self.y_position, title)
        self.y_position -= 40

    def create_subtitle(self, total_submissions):
        self.canvas.setFont("Arial", 11)
        subtitle = f"{total_submissions} submissions were found on the OJS platform:"
        self.canvas.drawString(50, self.y_position, subtitle)
        self.y_position -= 20

    def create_submissions_subtitle(self, subtitle_text):
         # Horizontal line after the subtitle
        self.canvas.line(50, self.y_position, self.width - 50, self.y_position)
        self.y_position -= 20
         # Subtitle
        self.canvas.setFont("Arial", 11)
        self.canvas.drawString(50, self.y_position, f"{subtitle_text}")
        self.y_position -= 20

    def insert_submissions(self, submission_text):
        self.canvas.drawString(70, self.y_position, f"- {submission_text}")
        self.y_position -= 20

    def save_pdf(self):
        self.canvas.save()
        print(f"Report saved as: {self.pdf_name}")


# Sample data
pending_submissions = ["Submission 1", "Submission 2"]
scheduled_submissions = [("Submission 3", "10/10/2024"), ("Submission 4", "12/10/2024")]
approved_submissions = [("Submission 5", ("11/10/2024", "upload_link")), ("Submission 6", ("12/10/2024", "upload_link"))]
rejected_submissions = [("Submission 7", ("13/10/2024", "comment 1")), ("Submission 8", ("14/10/2024", "comment 2"))]

# Creating the report
report = ReportPDF()
total_submissions = len(pending_submissions) + len(scheduled_submissions) + len(approved_submissions) + len(rejected_submissions)
report.create_title()
report.create_subtitle(total_submissions)
report.create_submissions_subtitle('Com o status de "Pendente", foram encontradas as seguintes submissões:')
for submission in pending_submissions:
    report.insert_submissions(submission)
report.save_pdf()