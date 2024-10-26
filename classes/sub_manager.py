import os
import sys
import json
import pandas as pd

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), os.path.pardir)))
from constants.constants import REGISTRY_FILE, LAST_RUN_FILE
from datetime import datetime
from typing import List

class SubmissionManager:
    """
    A class to manage submissions befroe saving it in the records, including adding, editing, removing, and retrieving submission details.

    Attributes:
        json_file (str): The path to the JSON file where submission data is stored.
        data (dict): The dictionary containing submission data.
    """

    def __init__(self, json_file: str = REGISTRY_FILE):
        """
        Initializes the SubmissionManager class and loads submission data from the JSON file.

        Args:
            json_file (str): The path to the JSON file where submission data is stored. Defaults to REGISTRY_FILE.
        """
        self.json_file = json_file
        try:
            with open(self.json_file, 'r') as file:
                self.data = json.load(file)
        except FileNotFoundError:
            self.data = {}

    def save(self):
        """
        Saves the changes to the JSON file.
        """
        with open(self.json_file, 'w') as file:
            json.dump(self.data, file, indent=4, default=str)

    def add_submission(self, submission_id: int, file_ids: list, filenames: List[str], last_updated: str):
        """
        Adds a new submission or updates an existing one.

        Args:
            submission_id (int): The ID of the submission.
            file_ids (list): A list of file IDs associated with the submission.
            filenames (List[str]): A list of filenames associated with the submission.
            last_updated (str): The last updated timestamp for the submission.
        """
        self.data[str(submission_id)] = {
            "FileIds": file_ids,
            "Filenames": filenames,
            "LastUpdated": last_updated
        }
        self.save()

    def edit_submission(self, submission_id: int, file_ids: list = None, filenames: List[str] = None, last_updated: str = None):
        """
        Edits the details of an existing submission.

        Args:
            submission_id (int): The ID of the submission.
            file_ids (list, optional): A list of new file IDs to update. Defaults to None.
            filenames (List[str], optional): A list of new filenames to update. Defaults to None.
            last_updated (str, optional): The new last updated timestamp. Defaults to None.
        """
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
        """
        Removes a submission by its ID.

        Args:
            submission_id (int): The ID of the submission to remove.
        """
        if submission_id in self.data:
            del self.data[str(submission_id)]
            self.save()
        else:
            print(f"Submissão {submission_id} não encontrada.")

    def get_submission(self, submission_id: int):
        """
        Retrieves the details of a submission by its ID.

        Args:
            submission_id (int): The ID of the submission to retrieve.

        Returns:
            dict: The details of the submission, or None if not found.
        """
        return self.data.get(str(submission_id), None)

    def already_uploaded(self, submission_id: int) -> bool:
        """
        Checks if a submission has already been uploaded based on its ID.

        Args:
            submission_id (int): The ID of the submission to check.

        Returns:
            bool: True if the submission has been uploaded, False otherwise.
        """
        return str(submission_id) in self.data

class RegisterRun:
    """
    A class to manage the registration of runs, including editing statuses, setting new dates, and retrieving data.

    Attributes:
        json_file (str): The path to the JSON file where run data is stored.
        data (dict): The dictionary containing run data.
    """

    def __init__(self, json_file: str = LAST_RUN_FILE):
        """
        Initializes the RegisterRun class and loads run data from the JSON file.

        Args:
            json_file (str): The path to the JSON file where run data is stored. Defaults to LAST_RUN_FILE.
        """
        self.json_file = json_file
        try:
            with open(self.json_file, 'r') as file:
                self.data = json.load(file)
        except FileNotFoundError:
            self.data = {}

    def save(self):
        """
        Saves the changes to the JSON file.
        """
        with open(self.json_file, 'w') as file:
            json.dump(self.data, file, indent=4, default=str)

    def edit_a_status(self, status: str, new_value: int = None):
        """
        Edits the details of an existing status.

        Args:
            status (str): The status to edit.
            new_value (int, optional): The new value for the status. Defaults to None.
        """
        if status in self.data['status']:
            self.data['status'][status] = new_value
            self.save()
        else:
            print(f"Status {status} não encontrado.")

    def set_new_date(self, date: str):
        """
        Sets a new date for the last run.

        Args:
            date (str): The new date to set.
        """
        self.data['last_run'] = date
        self.save()

    def retrieve_content_as_dataframe(self) -> pd.DataFrame:
        """
        Returns the content of the JSON file as a DataFrame.

        Returns:
            pd.DataFrame: The content of the JSON file as a DataFrame.
        """
        return pd.DataFrame(self.data['status'], index=[0])

    def retrieve_last_date(self) -> str:
        """
        Returns the date of the last run.

        Returns:
            str: The date of the last run.
        """
        return self.data['last_run']