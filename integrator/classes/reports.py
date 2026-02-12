import os
import sys

#TODO IMPORTANTE - OS PDFS ESTAO ESCREVENDO APENAS NA PRIMEIRA PAGINA <> CORRIGIR PARA SISTEMA DE ELEMENTS
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), os.path.pardir)))

from constants.constants import LEFT_LOGO_PATH, RIGHT_LOGO_PATH
from constants.constants import LOGS_LEVEL, LOGS_PATH

from datetime import datetime, timedelta
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
from datetime import datetime
from loguru import logger

logger.remove()
logger.add(LOGS_PATH,
           level=LOGS_LEVEL,
           mode='a',
           rotation='5 MB'
           )

class ReportPDF:
    """
    A class to create PDF reports for the integration between OJS and DSpace.

    Attributes:
        subtitle_created (dict): A dictionary to track created subtitles.
        pdf_name (str): The name of the PDF file.
        canvas (reportlab.pdfgen.canvas.Canvas): The canvas object for drawing on the PDF.
        width (float): The width of the PDF page.
        height (float): The height of the PDF page.
        y_position (float): The current y-axis position for drawing text.
    """

    def __init__(self):
        """
        Initializes the ReportPDF class, sets up the canvas, and inserts the header.
        """
        try:
            logger.info("Initializing ReportPDF class.")
            self.subtitle_created = {}
            self.pdf_name = f"reports/execution_report_{datetime.now().strftime('%d%m%Y_%H%M')}.pdf"
            self.canvas = canvas.Canvas(self.pdf_name, pagesize=A4)
            self.width, self.height = A4
            self.y_position = self.height - 50
            self.insert_header(LEFT_LOGO_PATH, RIGHT_LOGO_PATH)
            logger.success(f"PDF report initialized: {self.pdf_name}")
        except Exception as e:
            logger.error(f"Failed to initialize ReportPDF: {e}")

    def insert_header(self, left_logo_path, right_logo_path):
        """
        Inserts a header with logos on the PDF.

        Args:
            left_logo_path (str): The file path to the left logo.
            right_logo_path (str): The file path to the right logo.
        """
        try:
            self.canvas.drawImage(left_logo_path, 50, self.height - 100, width=100, height=50, preserveAspectRatio=True)
            self.canvas.drawImage(right_logo_path, self.width - 150, self.height - 100, width=100, height=50, preserveAspectRatio=True)
            self.y_position -= 50
            logger.success("Header inserted.")
        except Exception as e:
            logger.error(f"Failed to insert header: {e}")

    def create_title(self):
        """
        Creates the title and subtitle for the PDF report.
        """
        try:
            self.canvas.setFont("Helvetica-Bold", 14)
            current_date = datetime.now().strftime("%d/%m/%Y - %H:%M")
            title = f"Relatório de execução da integração"
            logger.info("Center title.")
            text_width = self.canvas.stringWidth(title, "Helvetica", 14)
            self.canvas.drawString((self.width - text_width) / 2, self.y_position, title)
            self.y_position -= 20
            logger.info("Center subtitle.")
            subtitle = f"OJS -> DSpace - {current_date}"
            text_width = self.canvas.stringWidth(subtitle, "Helvetica", 14)
            self.canvas.drawString((self.width - text_width) / 2, self.y_position, subtitle)
            self.y_position -= 60
            logger.success("Title and subtitle created.")
        except Exception as e:
            logger.error(f"Failed to create title: {e}")

    def create_subtitle(self, total_submissions):
        """
        Creates a subtitle indicating the total number of submissions found.

        Args:
            total_submissions (int): The total number of submissions.
        """
        try:
            self.canvas.setFont("Helvetica", 11)
            subtitle = f"{total_submissions} submissões foram encontradas no portal do OJS:"
            self.canvas.drawString(50, self.y_position, subtitle)
            self.y_position -= 20
            logger.success(f"Subtitle created: {subtitle}")
        except Exception as e:
            logger.error(f"Failed to create subtitle: {e}")

    def create_submissions_subtitle(self, subtitle_text):
        """
        Creates a subtitle for a section of submissions.

        Args:
            subtitle_text (str): The text for the subtitle.
        """
        try:
            # Horizontal line after the subtitle
            self.canvas.line(50, self.y_position, self.width - 50, self.y_position)
            self.y_position -= 20
            # Subtitle
            self.canvas.setFont("Helvetica", 11)
            self.canvas.drawString(50, self.y_position, f"{subtitle_text}")
            self.y_position -= 20
            logger.success(f"Submissions subtitle created: {subtitle_text}")
        except Exception as e:
            logger.error(f"Failed to create submissions subtitle: {e}")

    def insert_submissions(self, submission_lines: list):
        """
        Inserts submission lines into the PDF.

        Args:
            submission_lines (list): A list of submission lines to insert.
        """
        try:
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
            logger.success("Submissions inserted.")
        except Exception as e:
            logger.error("Failed to insert submissions: {e}")

    def save_pdf(self):
        """
        Saves the PDF to the specified file path.
        """
        try:
            logger.info("Saving PDF.")
            self.canvas.save()
            print(f"Report saved as: {self.pdf_name}")
            logger.success(f"PDF saved: {self.pdf_name}")
            return self.pdf_name
        except Exception as e:
            logger.error(f"Failed to save PDF: {e}")

    def delete_old_reports(self):
        """
        Deletes all report files in the 'reports' directory that are older than one week based on the date in the filename.
        """
        try:
            logger.info("Starting deletion of old report files.")
            reports_dir = 'reports'
            current_time = datetime.now()
            files = os.listdir(reports_dir)
            for file_name in files:
                if file_name.startswith('execution_report_') and file_name.endswith('.pdf'):
                    date_str = file_name[len('execution_report_'):-4]
                    try:
                        file_datetime = datetime.strptime(date_str, '%d%m%Y_%H%M')
                        delta = current_time - file_datetime
                        if delta.days > 7:
                            file_path = os.path.join(reports_dir, file_name)
                            os.remove(file_path)
                            logger.info(f"Deleted old report: {file_name}")
                    except ValueError:
                        logger.warning(f"Filename {file_name} does not match expected date format.")
                        pass
            logger.success("Old report files deletion completed.")
        except Exception as e:
            logger.error(f"Failed to delete old reports: {e}")