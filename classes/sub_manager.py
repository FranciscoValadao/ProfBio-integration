import os
import sys
import json
import pandas as pd

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), os.path.pardir)))
from constants.constants import REGISTRY_FILE, LAST_RUN_FILE
from datetime import datetime
from typing import List

class SubmissionManager:
    def __init__(self, json_file: str = REGISTRY_FILE):
        self.json_file = json_file
        try:
            with open(self.json_file, 'r') as file:
                self.data = json.load(file)
        except FileNotFoundError:
            self.data = {}

    def save(self):
        """Salva as mudanças no arquivo JSON."""
        with open(self.json_file, 'w') as file:
            json.dump(self.data, file, indent=4, default=str)

    def add_submission(self, submission_id: int, file_ids: list, filenames: List[str], last_updated: str):
        """Adiciona uma nova submissão ou atualiza uma existente."""
        self.data[str(submission_id)] = {
            "FileIds": file_ids,
            "Filenames": filenames,
            "LastUpdated": last_updated
        }
        self.save()

    def edit_submission(self, submission_id: int, file_ids: list = None, filenames: List[str] = None, last_updated: str = None):
        """Edita os detalhes de uma submissão existente."""
        if submission_id in self.data:
            if file_ids is not None:
                self.data[str(submission_id)]["FileId"] = file_ids
            if filenames is not None:
                self.data[str(submission_id)]["Filenames"] = filenames
            if last_updated is not None:
                self.data[str(submission_id)]["LastUpdated"] = last_updated
            self.save()
        else:
            print(f"Submissão {submission_id} não encontrada.")

    def remove_submission(self, submission_id: int):
        """Remove uma submissão pelo SubmissionId."""
        if submission_id in self.data:
            del self.data[str(submission_id)]
            self.save()
        else:
            print(f"Submissão {submission_id} não encontrada.")

    def get_submission(self, submission_id: int):
        """Recupera as informações de uma submissão pelo SubmissionId."""
        return self.data.get(str(submission_id), None)

    def already_uploaded(self, submission_id: int) -> bool:
        """Verifica se uma submissão já foi enviada (baseada no SubmissionId)."""
        return str(submission_id) in self.data

class RegisterRun():
    def __init__(self, json_file: str = LAST_RUN_FILE):
        self.json_file = json_file
        try:
            with open(self.json_file, 'r') as file:
                self.data = json.load(file)
        except FileNotFoundError:
            self.data = {}

    def save(self):
        """Salva as mudanças no arquivo JSON."""
        with open(self.json_file, 'w') as file:
            json.dump(self.data, file, indent=4, default=str)

    def edit_a_status(self, status: str, new_value: int = None):
        """Edita os detalhes de um status existente."""
        if status in self.data['status']:
            self.data['status'][status] = new_value
            self.save()
        else:
            print(f"Status {status} não encontrado.")
    def set_new_date(self, date: str):
        """Edita os detalhes de um status existente."""
        self.data['last_run'] = date
        self.save()

    def retrieve_content_as_dataframe(self):
        """Retorna o conteúdo do arquivo JSON como um DataFrame."""
        return pd.DataFrame(self.data['status'], index=[0])

    def retrieve_last_date(self):
        """Retorna a data do último registro."""
        return self.data['lastRun']