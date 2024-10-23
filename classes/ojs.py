import requests
from dotenv import load_dotenv
import os
import sys
import re
from bs4 import BeautifulSoup
from loguru import logger

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), os.path.pardir)))

from constants.constants import TEMP_FILES, LOGS_LEVEL

logger.add('logs.txt',
           level=LOGS_LEVEL,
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
        try:
            self.csrf = self.get_csrf()
            self.ssid = self.get_ssid()
            self.submissions = self.get_submissions()
            self.categories = self.get_categories_ids()
            logger.success("OJS class initiated.")
        except Exception as e:
            logger.error(f"Error initializing OJS class: {str(e)}")
            raise

    def get_csrf(self):
        try:
            response = self.session.get('https://submissaorepositorio-hml.profbio.ufmg.br/index/login')
            texto = response.text
            resultado = re.search(r'value="([a-zA-Z0-9]+)"', texto)
            logger.success(f"CSRF token found")
            return resultado.group(1) if resultado else None
        except Exception as e:
            logger.error(f"Error fetching CSRF token: {str(e)}")
            return None

    def get_ssid(self):
        try:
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
        except Exception as e:
            logger.error(f"Error fetching SSID: {str(e)}")
            return None

    def get_submissions(self):
        logger.debug("Fetching submissions.")
        try:
            url = self.OJSresturl + '/submissions'
            response = self.session.get(url)
            data = response.json()
            logger.success("Submissions found.")
            return data
        except Exception as e:
            logger.error(f"Error fetching submissions: {str(e)}")
            return {}

    def separate_submissions_by_status(self):
        try:
            status_dict = {'QUEUED': [], 'SCHEDULED': [], 'PUBLISHED': [], 'DECLINED': []}
            for item in self.submissions.get('items', []):
                for pub in item.get('publications', []):
                    pub['stageId'] = item.get('stageId', 1)
                    pub['dateLastActivity'] = item.get('dateLastActivity', '')
                    pub['dateSubmitted'] = item.get('dateSubmitted', '')
                    match item.get('status', 0):
                        case 1:
                            status_dict['QUEUED'].append(pub)
                        case 5:
                            status_dict['SCHEDULED'].append(pub)
                        case 3:
                            status_dict['PUBLISHED'].append(pub)
                        case 4:
                            status_dict['DECLINED'].append(pub)
                        case _:
                            pass
            return status_dict
        except Exception as e:
            logger.error(f"Error separating submissions by status: {str(e)}")
            return {}

    def get_submission_file_ids_and_mimetypes(self, submission_id):
        try:
            url = self.OJSresturl + f'/submissions/{submission_id}/files'
            response = self.session.get(url)
            items = response.json().get('items', [])
            id_mime = []
            for item in items:
                id_mime.append(
                    {'file_id':item.get('fileId', None),
                    'mimetype':item.get('mimetype', None)})
            logger.success(f"File ID and mimetype for submission {submission_id} found!")
            return id_mime
        except Exception as e:
            logger.error(f"Error fetching file ID and mimetype for submission {submission_id}: {str(e)}")
            return None, None

    def get_submission_file_url_and_name(self, file_id, submission_id, stage_id=1):
        try:
            url = self.OJSresturl + f'/submissions/{submission_id}/files/{file_id}?stageId={stage_id}'
            response = self.session.get(url)
            data = response.json()
            return {'url':data.get('url', None),
                 'name':data.get('name', None)}
        except Exception as e:
            logger.error(f"Error fetching file URL for file {file_id} in submission {submission_id}: {str(e)}")
            return None

    def download_file(self, url, title):
        try:
            response = self.session.post(url)
            if response.status_code == 200:
                file_path = os.path.join(TEMP_FILES, title)
                file_name, file_extension = os.path.splitext(title)
                counter = 1
                while os.path.exists(file_path):
                    file_path = os.path.join(TEMP_FILES, f'{file_name}({counter}){file_extension}')
                    counter += 1
                with open(file_path, 'wb') as f:
                    f.write(response.content)
                logger.success(f'File {file_path} downloaded successfully.')
                return file_path.split('\\')[-1]
            else:
                logger.error(f'Failed to download file. Status code: {response.status_code}')
                return None
        except Exception as e:
            logger.error(f"Error downloading file from {url}: {str(e)}")
            return None

    def get_galleys_files(self, submission):
        """The galley is the final form of the article
        – editing, copy edited, and laid out –
        that is posted to the OJS site for reading
        """
        files = []
        galleys = submission['galleys']
        for gal in galleys:
            files.append(gal['file'])
        return files

    def get_publication(self, publication_id, submission_id):
        try:
            url = self.OJSresturl + f'/submissions/{submission_id}/publications/{publication_id}'
            response = self.session.get(url)
            data = response.json()
            logger.success('Publication found')
            return data
        except Exception as e:
            logger.error(f"Error fetching publication {publication_id} for submission {submission_id}: {str(e)}")
            return None

    def get_categories_ids(self):
        try:
            url = 'https://submissaorepositorio-hml.profbio.ufmg.br/revista/$$$call$$$/grid/settings/category/category-category-grid/edit-category?'
            response = self.session.get(url)
            page_content = response.json()['content']
            soup = BeautifulSoup(page_content, 'html.parser')
            options = soup.find_all('option')
            categories_ids = {}
            for opt in options:
                try:
                    id = int(opt.get('value'))
                except ValueError:
                    continue
                category = opt.text.split(' - ')[1]
                categories_ids[id] = category
            return categories_ids
        except Exception as e:
            logger.error(f"Error fetching categories IDs: {str(e)}")
            return {}



if __name__ == '__main__':
    try:
        ojs = OJS()
        submission_status_dict = ojs.separate_submissions_by_status()
    except Exception as e:
        logger.critical(f"Critical error in main execution: {str(e)}")
