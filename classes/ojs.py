import requests
from dotenv import load_dotenv
import os
import re
from bs4 import BeautifulSoup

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
        url = self.OJSresturl + '/submissions'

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
        url = self.OJSresturl + f'/submissions/{submission_id}/files'
        response = self.session.get(url)
        file_id = response.json().get('items', [])[0].get('fileId', None)
        return file_id

    def get_submission_file_url(self, file_id, submission_id):
        url = self.OJSresturl + f'/submissions/{submission_id}/files/{file_id}?stageId=1'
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
        url = self.OJSresturl + f'/submissions/{submission_id}/publications/{publication_id}'
        response = self.session.get(url)
        data = response.json()
        return data

    def get_categories_ids(self):
        url = 'https://submissaorepositorio-hml.profbio.ufmg.br/revista/$$$call$$$/grid/settings/category/category-category-grid/edit-category?'
        response = self.session.get(url)
        page_content = response.json()['content']
        soup = BeautifulSoup(page_content, 'html.parser')
        options = soup.find_all('option')
        categories_ids = {}
        for opt in options:
            try:
                id = int(opt.get('value'))
            except:
                continue
            category = opt.text
            categories_ids[id] = category
        self.category = categories_ids
        ...

if __name__ == '__main__':
    OJS = OJS()
    OJS.get_categories_ids()
    submissions = OJS.get_submissions()
    relevant_info = OJS.get_relevant_infos_from_submission(submissions)

