import requests
from dotenv import load_dotenv
import os
import sys
import re
from bs4 import BeautifulSoup
import mimetypes
from loguru import logger

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), os.path.pardir)))

from utils.constants import TEMP_FILES

logger.add('logs.txt',
           level='WARNING',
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
        self.submissions = self.get_submissions()
        self.categories = self.get_categories_ids()
        logger.success("OJS class iniciated.")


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

    def get_submission_file_id_and_mimetype(self, submission_id):
        url = self.OJSresturl + f'/submissions/{submission_id}/files'
        response = self.session.get(url)
        file_id = response.json().get('items', [])[0].get('fileId', None) #TODO pegar todos os file_ids
        mimetype = response.json().get('items', [])[0].get('mimetype', None) #TODO pegar todos os mimetype
        #TODO ter certeza que só da pra ter 1 arquivo por submission
        return file_id, mimetype #TODO retornar listas

    def get_submission_file_url(self, file_id, submission_id):
        url = self.OJSresturl + f'/submissions/{submission_id}/files/{file_id}?stageId=1'
        response = self.session.get(url)
        data = response.json()
        return data.get('url', None)

    def download_file(self, url, title, extension):
        response = self.session.post(url)
        if response.status_code == 200:
            with open(os.path.join(TEMP_FILES,f'{title}{extension}'), 'wb') as f:
                f.write(response.content)
            logger.success('File downloaded successfully.')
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
            category = opt.text.split(' - ')[1]
            categories_ids[id] = category
        return categories_ids

if __name__ == '__main__':
    ojs = OJS()
    submission_status_dict = ojs.separate_submissions_by_status()


