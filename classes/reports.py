import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), os.path.pardir)))

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
from datetime import datetime

class RelatorioPDF:
    def __init__(self):
        self.nome_pdf = f"relatorio_execucao_{datetime.now().strftime('%d%m%Y_%H%M')}.pdf"
        self.canvas = canvas.Canvas(self.nome_pdf, pagesize=A4)
        self.largura, self.altura = A4
        self.y_position = self.altura - 50  # Posição inicial no eixo Y
        # Registrando fontes Arial
        pdfmetrics.registerFont(TTFont('Arial', 'Arial.ttf'))
        pdfmetrics.registerFont(TTFont('Arial-Bold', 'Arial.ttf'))

    def criar_titulo(self):
        self.canvas.setFont("Arial-Bold", 14)
        data_atual = datetime.now().strftime("%d/%m/%Y - %H:%M")
        titulo = f"Relatório de execução da integração entre OJS e DSPACE - {data_atual}"
        # Centralizar o título
        text_width = self.canvas.stringWidth(titulo, "Arial-Bold", 14)
        self.canvas.drawString((self.largura - text_width) / 2, self.y_position, titulo)
        self.y_position -= 40

    def criar_subtitulo(self, total_submissoes):
        self.canvas.setFont("Arial", 11)
        subtitulo = f"Foram encontradas {total_submissoes} submissões na plataforma OJS:"
        # Justificar o subtítulo
        self.canvas.drawString(50, self.y_position, subtitulo)
        self.y_position -= 20
        # Linha horizontal após o subtítulo
        self.canvas.line(50, self.y_position, self.largura - 50, self.y_position)
        self.y_position -= 20

    def inserir_submissoes_espera(self, submissoes_espera):
        self.canvas.setFont("Arial", 11)
        self.canvas.drawString(50, self.y_position, f"{len(submissoes_espera)} em espera:")
        self.y_position -= 20
        for nome in submissoes_espera:
            self.canvas.drawString(70, self.y_position, f"- {nome}")
            self.y_position -= 20
        # Linha horizontal após as submissões em espera
        self.canvas.line(50, self.y_position, self.largura - 50, self.y_position)
        self.y_position -= 20

    def inserir_submissoes_agendadas(self, submissoes_agendadas):
        self.canvas.setFont("Arial", 11)
        self.canvas.drawString(50, self.y_position, f"{len(submissoes_agendadas)} agendadas:")
        self.y_position -= 20
        for nome, data_agenda in submissoes_agendadas:
            self.canvas.drawString(70, self.y_position, f"- {nome}: {data_agenda}")
            self.y_position -= 20
        # Linha horizontal após as submissões agendadas
        self.canvas.line(50, self.y_position, self.largura - 50, self.y_position)
        self.y_position -= 20

    def inserir_submissoes_aprovadas(self, submissoes_aprovadas):
        self.canvas.setFont("Arial", 11)
        self.canvas.drawString(50, self.y_position, f"{len(submissoes_aprovadas)} aprovadas:")
        self.y_position -= 20
        for nome, detalhes in submissoes_aprovadas:
            data_aprovacao, link_upload = detalhes
            self.canvas.drawString(70, self.y_position, f"- {nome}: {data_aprovacao}, {link_upload}")
            self.y_position -= 20
        # Linha horizontal após as submissões aprovadas
        self.canvas.line(50, self.y_position, self.largura - 50, self.y_position)
        self.y_position -= 20

    def inserir_submissoes_reprovadas(self, submissoes_reprovadas):
        self.canvas.setFont("Arial", 11)
        self.canvas.drawString(50, self.y_position, f"{len(submissoes_reprovadas)} reprovadas:")
        self.y_position -= 20
        for nome, detalhes in submissoes_reprovadas:
            data_reprovacao, comentarios = detalhes
            self.canvas.drawString(70, self.y_position, f"- {nome}: {data_reprovacao}, {comentarios}")
            self.y_position -= 20
        # Linha horizontal após as submissões reprovadas
        self.canvas.line(50, self.y_position, self.largura - 50, self.y_position)
        self.y_position -= 20

    def salvar_pdf(self):
        self.canvas.save()
        print(f"Relatório salvo como: {self.nome_pdf}")

# Exemplo de como usar a classe

# Dados de exemplo
submissoes_espera = ["Submissão 1", "Submissão 2"]
submissoes_agendadas = [("Submissão 3", "10/10/2024"), ("Submissão 4", "12/10/2024"),("Submissão 3", "10/10/2024"), ("Submissão 4", "12/10/2024"), ("Submissão 3", "10/10/2024"), ("Submissão 4", "12/10/2024")]
submissoes_aprovadas = [("Submissão 5", ("11/10/2024", "link_para_upload")), ("Submissão 6", ("12/10/2024", "link_para_upload"))]
submissoes_reprovadas = [("Submissão 7", ("13/10/2024", "comentário 1")), ("Submissão 8", ("14/10/2024", "comentário 2"))]

# Criação do relatório
relatorio = RelatorioPDF()
total_submissoes = len(submissoes_espera) + len(submissoes_agendadas) + len(submissoes_aprovadas) + len(submissoes_reprovadas)
relatorio.criar_titulo()
relatorio.criar_subtitulo(total_submissoes)
relatorio.inserir_submissoes_espera(submissoes_espera)
relatorio.inserir_submissoes_agendadas(submissoes_agendadas)
relatorio.inserir_submissoes_aprovadas(submissoes_aprovadas)
relatorio.inserir_submissoes_reprovadas(submissoes_reprovadas)
relatorio.salvar_pdf()
