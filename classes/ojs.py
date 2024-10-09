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

    def get_submission_file_url(self, file_id, submission_id):
        url = self.OJSresturl + f'/revista/api/v1/submissions/{submission_id}/files/{file_id}?stageId=1'
        headers={"Authorization": self.auth}
        response = requests.request("GET", url, headers=headers)
        data = response.json()
        self.ssid = response.headers['Set-Cookie'].split(';')[0]
        return data.get('url', None)

    def download_file(self, url):
        headers={'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/129.0.0.0 Safari/537.36 Edg/129.0.0.0',
                 "Cookie": 'OJSSID=e584ifelmqj0igr2lajp4l31dj'} #esse id é o do navegador, valido até 8 de novembro - precisamos de uma forma de obter um id equivalente via codigo
        response =  requests.request("GET", url, headers=headers)
        pdf_file_content = response.content
        if response.status_code == 200:
            # Save the downloaded file
            with open('downloaded_file.pdf', 'wb') as f:
                f.write(response.content)
            print('File downloaded successfully.')
        return response.content

if __name__ == '__main__':
    OJS = OJS()
    #data = OJS.get_submissions()
    #status = OJS.separate_publications_by_status()
    #file = OJS.get_submission_files(5)
    download_url = OJS.get_submission_file_url(4,5)
    pdf = OJS.download_file(download_url)

