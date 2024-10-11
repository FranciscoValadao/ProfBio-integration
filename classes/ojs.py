import requests
from dotenv import load_dotenv
import os
import re

from loguru import logger

logger.add('logs.txt',
           level='SUCCESS',
           mode='a',
           rotation='5 MB'
           )

load_dotenv()

class OJS:
    def __init__(self):
        logger.debug("Initializing OJS class.")
        self.OJSresturl = os.getenv('OJS')
        self.username = os.getenv('OJS_user')
        self.password = os.getenv('OJS_pass')
        self.auth = os.getenv('OJS_key')
        self.session = requests.Session()
        self.session.headers.update({"Authorization": self.auth})
        self.csrf = self.get_csrf()
        self.ssid = self.get_ssid()
        logger.debug("OJS class initialized successfully.")
        logger.success('teste')

    def get_csrf(self):
        response = self.session.get('https://submissaorepositorio-hml.profbio.ufmg.br/index/login')
        texto = response.text
        resultado = re.search(r'value="([a-zA-Z0-9]+)"', texto)
        return resultado.group(1) if resultado else None

    def get_ssid(self):
        payload = {
            'csrfToken': self.csrf,
            'source': '/index.php/index/admin',
            'username': self.username,
            'password': self.password,
            'remember': '1'
        }
        response = self.session.post('https://submissaorepositorio-hml.profbio.ufmg.br/index/login/signIn', data=payload)
        ssid = response.headers.get('Set-Cookie', '').split(';')[0]
        return ssid

    def get_submissions(self):
        logger.debug("Fetching submissions.")
        url = self.OJSresturl + '/revista/api/v1/submissions'

        response = self.session.get(url)
        data = response.json()
        self.submissions = data
        return data

    def separate_submissions_by_status(self):
        status_dict = {'QUEUED': [], 'SCHEDULED': [], 'PUBLISHED': [], 'DECLINED': []}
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

    def get_submission_file_id(self, submission_id):
        url = self.OJSresturl + f'/revista/api/v1/submissions/{submission_id}/files'
        response = self.session.get(url)
        file_id = response.json().get('items', [])[0].get('fileId', None)
        return file_id

    def get_submission_file_url(self, file_id, submission_id):
        url = self.OJSresturl + f'/revista/api/v1/submissions/{submission_id}/files/{file_id}?stageId=1'
        response = self.session.get(url)
        data = response.json()
        return data.get('url', None)

    def download_file(self, url):
        response = self.session.post(url)
        if response.status_code == 200:
            with open('downloaded_file.pdf', 'wb') as f:
                f.write(response.content)
            print('File downloaded successfully.')
        return response.content

    def get_publication(self, publication_id, submission_id):
        url = self.OJSresturl + f'/revista/api/v1/submissions/{submission_id}/publications/{publication_id}'
        response = self.session.get(url)
        data = response.json()
        return data

    def get_relevant_infos_from_submission(self, submissions):
        relevant_info = {}
        for sub in submissions['items']:
            new_id = sub['id']
            relevant_info[new_id] = {}
            relevant_info[new_id]['status'] = sub['statusLabel']
            relevant_info[new_id]['dateSubmitted'] = sub['dateSubmitted']
            relevant_info[new_id]['dateLastActivity'] = sub['dateLastActivity']
            relevant_info[new_id]['title'] = sub['publications'][0]['title']
            relevant_info[new_id]['subtitle'] = sub['publications'][0]['subtitle']
        return relevant_info
    
    def analyze_status(self, relevant_info):

        for sub in relevant_info:
            match sub['status']: #TODO verificar existencia de outros status e decidir o que fazer com eles
                case 'Em fila':
                    #TODO add to Agendado's list
                    ...
                case 'Aprovado':
                    #TODO collect_article()
                    #TODO collect_params()
                    ...
                case 'Recusado':
                    #TODO add to Recusado's list
                    ...
        ...

if __name__ == '__main__':
    OJS = OJS()
    submissions = OJS.get_submissions()
    relevant_info = OJS.get_relevant_infos_from_submission(submissions)

