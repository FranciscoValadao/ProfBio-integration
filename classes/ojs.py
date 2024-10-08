import requests
from dotenv import load_dotenv
import os
import json
import pandas as pd

load_dotenv()

class OJS:
    def __init__(self):
        self.OJSresturl = os.getenv('OJS')
        self.username = os.getenv('OJS_user')
        self.password = os.getenv('OJS_pass')
        self.auth= os.getenv('OJS_key')

    def get_submissions(self):
        url = self.OJSresturl + '/revista/api/v1/submissions'
        headers={"Authorization": self.auth}
        response = requests.request("GET", url, headers=headers)
        data = response.json()
        self.submissions = data
        return data

    def separate_publications_by_status(self):
        status_dict = {'QUEUED': [],'SCHEDULED': [],'PUBLISHED': [],'DECLINED': []}
        for item in self.submissions.get('items', []):
            for pub in item.get('publications', []):
                match pub.get('status', 0):
                    case 1:
                        status_dict['QUEUED'].append(pub)
                    case 3:
                        status_dict['SCHEDULED'].append(pub)
                    case 4:
                        status_dict['PUBLISHED'].append(pub)
                    case 5:
                        status_dict['DECLINED'].append(pub)
                    case _:
                        pass
        return status_dict

    def get_submission_files(self,submissionId):
        url = self.OJSresturl + f'/revista/api/v1/submissions/{submissionId}/files'
        headers={"Authorization": self.auth}
        response = requests.request("GET", url, headers=headers)

if __name__ == '__main__':
    OJS = OJS()
    # data = OJS.get_submissions()
    # status = OJS.separate_publications_by_status()
    file = OJS.get_submission_files(1)
