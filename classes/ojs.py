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

    def get_submissions(self):
        logger.debug("Fetching submissions.")
        url = self.OJSresturl + '/revista/api/v1/submissions'
        response = self.session.get(url)
        if response.status_code == 200:
            data = response.json()
            self.submissions = data
            logger.debug("Submissions collected.")
            return data
        else:
            logger.error(f"Failed to fetch submissions. Status code: {response.status_code}")
            return None

    def get_csrf(self):
        response = self.session.get('https://submissaorepositorio-hml.profbio.ufmg.br/index/login')
        if response.status_code == 200:
            texto = response.text
            resultado = re.search(r'value="([a-zA-Z0-9]+)"', texto)
            csrf_token = resultado.group(1) if resultado else None
            if csrf_token:
                logger.debug("CSRF token collected.")
                return csrf_token
            else:
                logger.error("Failed to collect CSRF.")
                return None
        else:
            logger.error(f"CSRF request failed. Status: {response.status_code}")
            return None

    def get_ssid(self):
        payload = {
            'csrfToken': self.csrf,
            'source': '/index.php/index/admin',
            'username': self.username,
            'password': self.password,
            'remember': '1'
        }
        response = self.session.post('https://submissaorepositorio-hml.profbio.ufmg.br/index/login/signIn', data=payload)
        if response.status_code == 200:
            ssid = response.headers.get('Set-Cookie', '').split(';')[0]
            logger.debug("Session ID (SSID) collected.")
            return ssid
        else:
            logger.error(f"SSID request failed. Status: {response.status_code}")
            return None

    def separate_publications_by_status(self):
        status_dict = {'QUEUED': [], 'SCHEDULED': [], 'PUBLISHED': [], 'DECLINED': []}
        if hasattr(self, 'submissions') and self.submissions:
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
                            logger.warning(f"Unknown publication status: {pub.get('status')}")
                            pass
            logger.debug("Publications separated by status successfully.")
            return status_dict
        else:
            logger.error("No submissions data available to separate publications.")
            return status_dict

    def get_submission_files(self, submission_id):
        logger.debug(f"Fetching files for submission ID: {submission_id}.")
        url = self.OJSresturl + f'/revista/api/v1/submissions/{submission_id}/files'
        response = self.session.get(url)
        if response.status_code == 200:
            logger.debug(f"Files for submission ID {submission_id} collected.")
            return response.json()
        else:
            logger.error(f"Submission ID request failed. {submission_id}. Status: {response.status_code}")
            return None

    def get_submission_file_url(self, file_id, submission_id):
        logger.debug(f"Fetching file URL for file ID {file_id} and submission ID {submission_id}.")
        url = self.OJSresturl + f'/revista/api/v1/submissions/{submission_id}/files/{file_id}?stageId=1'
        response = self.session.get(url)
        if response.status_code == 200:
            data = response.json()
            file_url = data.get('url', None)
            if file_url:
                logger.debug("File URL collected.")
                return file_url
            else:
                logger.error("File URL not found.")
                return None
        else:
            logger.error(f"File URL request failed. Status: {response.status_code}")
            return None

    def download_file(self, url):
        logger.debug(f"Downloading file from URL: {url}")
        response = self.session.post(url)
        if response.status_code == 200:
            with open('downloaded_file.pdf', 'wb') as f:
                f.write(response.content)
            logger.debug("File downloaded successfully.")
            return response.content
        else:
            logger.error(f"Failed to download file. Status: {response.status_code}")
            return None

    def get_publication(self, publication_id, submission_id):
        logger.debug(f"Fetching publication ID {publication_id} for submission ID {submission_id}.")
        url = self.OJSresturl + f'/revista/api/v1/submissions/{submission_id}/publications/{publication_id}'
        response = self.session.get(url)
        if response.status_code == 200:
            data = response.json()
            logger.debug("Publication collected.")
            return data
        else:
            logger.error(f"Publication request failed. Status: {response.status_code}")
            return None

    def get_metadata_publication(self, publication):
        metadata = publication.get('keywords', {})
        if metadata:
            logger.debug("Metadata collected.")
            return metadata
        else:
            logger.error("No metadata found in the publication.")
            return None

if __name__ == '__main__':
    ojs = OJS()
    submisions = ojs.get_submissions()
    publication = ojs.get_publication(5,5)
    metadata = ojs.get_metadata_publication(publication)
    download_url = ojs.get_submission_file_url(4, 5)
    if download_url:
        pdf = ojs.download_file(download_url)
