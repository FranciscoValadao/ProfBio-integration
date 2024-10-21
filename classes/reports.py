import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), os.path.pardir)))

from constants.paths import LEFT_LOGO_PATH, RIGHT_LOGO_PATH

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
        self.y_position = self.height - 50
        self.insert_header(LEFT_LOGO_PATH, RIGHT_LOGO_PATH)

    def insert_header(self, left_logo_path, right_logo_path):
        self.canvas.drawImage(left_logo_path, 50, self.height - 100, width=100, height=50, preserveAspectRatio= True)
        self.canvas.drawImage(right_logo_path, self.width - 150, self.height - 100, width=100, height=50, preserveAspectRatio= True)
        self.y_position -= 50

    def create_title(self):
        self.canvas.setFont("Helvetica-Bold", 14)
        current_date = datetime.now().strftime("%d/%m/%Y - %H:%M")
        title = f"Relatório de execução da integração"
        # Center the title
        text_width = self.canvas.stringWidth(title, "Helvetica", 14)
        self.canvas.drawString((self.width - text_width) / 2, self.y_position, title)
        self.y_position -= 20
        # Center the subtitle
        subtitle = f"OJS -> DSpace - {current_date}"
        text_width = self.canvas.stringWidth(subtitle, "Helvetica", 14)
        self.canvas.drawString((self.width - text_width) / 2, self.y_position, subtitle)
        self.y_position -= 60

    def create_subtitle(self, total_submissions):
        self.canvas.setFont("Helvetica", 11)
        subtitle = f"{total_submissions} submissions were found on the OJS platform:"
        self.canvas.drawString(50, self.y_position, subtitle)
        self.y_position -= 20

    def create_submissions_subtitle(self, subtitle_text):
         # Horizontal line after the subtitle
        self.canvas.line(50, self.y_position, self.width - 50, self.y_position)
        self.y_position -= 20
         # Subtitle
        self.canvas.setFont("Helvetica", 11)
        self.canvas.drawString(50, self.y_position, f"{subtitle_text}")
        self.y_position -= 20

    def insert_submissions(self, submission_lines: list):
        for line in submission_lines:
            parts = line.split(':', 1)
            if len(parts) == 2:
                keyword, rest = parts
                self.canvas.setFont("Helvetica-Bold", 11)
                self.canvas.drawString(50, self.y_position, f"{keyword}:")
                text_width = self.canvas.stringWidth(f"{keyword}:", "Helvetica-Bold", 11)
                self.canvas.setFont("Helvetica", 11)
                self.canvas.drawString(50 + text_width, self.y_position, rest)
            else:
                self.canvas.setFont("Helvetica", 11)
                self.canvas.drawString(50, self.y_position, line)
            self.y_position -= 20
        self.y_position -= 30

    def save_pdf(self):
        self.canvas.save()
        print(f"Report saved as: {self.pdf_name}")


# Sample data
title_example = "Um grande exemplo de como ficará o relatório"
stage_example = "Edição"

queued_submission = [   f"- Titulo da publicação em fila: {title_example}",
                        f"      Ultimo estágio: {stage_example}",
                        f"      Data da última ocorrência: {datetime.now().strftime('%d/%m/%Y')}"]

scheduled_submission = f"Titulo da publicação agendada: {title_example},"

# Creating the report
report = ReportPDF()
report.create_title()
report.create_submissions_subtitle("Publicações em fila:")
for line in queued_submission:
    report.insert_submissions(line)
report.save_pdf()
