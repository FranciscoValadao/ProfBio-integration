import requests
from dotenv import load_dotenv
import os
import sys
import json
from loguru import logger
import dspace_rest_client

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), os.path.pardir)))

TEMP_FILES = os.path.join(sys.path[-1],'temp_files')

logger.add('logs.txt',
           level='SUCCESS',
           mode='a',
           rotation='5 MB'
           )

load_dotenv()

class Dspace:
    def __init__(self):
        self.dspaceresturl = os.getenv('DSPACE')
        self.username = os.getenv('DSPACE_user')
        self.password = os.getenv('DSPACE_pass')
        self.csrf, self.csrf_cookies = self.get_csrf()
        self.bearer = self.auth()
        self.headers = {'X-XSRF-TOKEN': self.csrf,
                   'Authorization': self.bearer,
                   'Cookie':self.csrf_cookies}
        logger.debug('Dspace class initiated.')
        self.USER_AGENT = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.3'

    def get_bearer(self, auth_response):
        return auth_response.headers['Authorization'].split(' ')[1]

    def auth(self):
        url = self.dspaceresturl + 'authn/login'
        payload = f'user={self.username}&password={self.password}'
        headers = {'X-XSRF-TOKEN': self.csrf,
                   'Cookie':self.csrf_cookies}
        headers['Content-Type'] = 'application/x-www-form-urlencoded'
        response = requests.post(url, headers=headers, data=payload)
        if response.status_code == 200:
            try:
                bearer = self.get_bearer(response)
                logger.debug('Auth token collected.')
            except Exception as e:
                bearer = None
                logger.error(f'Invalid Auth token. {e}')
            return bearer
        else:
            logger.error(f'Auth request failed. Status:{response.status_code}')
            return None

    def get_csrf(self):
        url = self.dspaceresturl + 'security/csrf'
        response = requests.get(url, headers={}, data={})
        xsrf = None
        csrf_cookies = None
        if response.status_code == 204:
            try:
                xsrf = response.headers['DSPACE-XSRF-TOKEN']
                csrf_cookies = response.headers['Set-Cookie'].split(';')[0]
                logger.debug('CSRF and Cookie collected.')
            except Exception as e:
                logger.error(f'Failed to collect CSRF. {e}')
        else:
            logger.critical(f'CSRF request failed. Status:{response.status_code}')
        return xsrf, csrf_cookies

    def get_collections(self):
        url = self.dspaceresturl + 'core/collections'
        response = requests.get(url, headers=self.headers, data={})
        if response.status_code == 200:
            r_json = response.json()
            n_pages = r_json['page']['totalPages']
            collections = r_json['_embedded']['collections']
            for page in (range(1, n_pages)):
                response = requests.get(url + f'?page={page}', headers=self.headers, data={})
                if response.status_code == 200:
                    r_json = response.json()
                    collections.extend(r_json['_embedded']['collections'])
                    logger.debug('Collection pages collected.')
                else:
                    logger.error(f'Failed request collections pages. Status:{response.status_code}')
        else:
            logger.error(f'Failed request collections. Status:{response.status_code}')
        return collections

    def get_workspace_item(self, id=None):
        if id:
            url = self.dspaceresturl + f'submission/workspaceitems/{id}'
        else:
            url = self.dspaceresturl + f'submission/workspaceitems'

        response = requests.get(url, headers=self.headers)
        if response.status_code == 200:
            logger.debug(f'Workspace item {id if id else "all"} collected.')
            return response.json()
        else:
            logger.error(f'Failed to get workspace item {id if id else "all"}. Status code: {response.status_code}')
            return None

    def get_external_sources(self):
        url = self.dspaceresturl + 'integration/externalsources'
        response = requests.get(url, headers=self.headers)
        if response.status_code == 200:
            logger.debug('External sources collected.')
            return response.json()
        else:
            logger.error(f'Failed to collect external sources. Status code: {response.status_code}')
            return None

    def get_status(self):
        url = self.dspaceresturl + 'authn/status'
        response = requests.get(url, headers=self.headers)
        if response.status_code == 200:
            auth_status = response.json()
            if not auth_status.get('authenticated'):
                logger.error('Authentication failed.')
                return None
            logger.debug('Auth status retrieved.')
            return response
        else:
            logger.error(f'Failed to get auth status. Status:{response.status_code}')
            return None

    def get_license(self):
        url = self.dspaceresturl + f"submission/workspaceitems/"
        headers = self.headers
        headers['Content-Type'] = 'application/json'
        payload = [{"op": "add", "path": "/sections/license/granted", "value": True}]
        response = requests.patch(url, headers=headers, data=json.dumps(payload))
        if response.status_code == 200:
            logger.debug('License granted.')
            return response.json()
        else:
            logger.error(f'Failed to grant license. Status: {response.status_code}')
            return {"error": f"Failed to grant license. Status: {response.status_code}", "details": response.text}

    def create_workspace_items(self, id, title):
        url = self.dspaceresturl + f'submission/workspaceitems?owningCollection={id}'
        try:
            with open(os.path.join(TEMP_FILES, f'{title}.pdf'), 'rb') as f:
                files = {'file': (f'{title}.pdf', f, 'application/pdf')}
                payload = {"op": "add", 
                           "path": "/sections/license",
                           "value": True,
                           }
                response = requests.post(url, headers=self.headers, data=payload, files=files)
            if response.status_code == 200:
                logger.debug(f'Workspace item created for collection {id}.')
                return response.json()
            else:
                logger.error(f'Failed to create workspace item for collection {id}.')
                return None
        except Exception as e:
            logger.error(f'Error while creating workspace item for collection {id}. {e}')
            return None

    def get_collections_names(self):
        collections = self.get_collections()
        name_id = {}
        for col in collections:
            name_id[col['name']] = col['id']
        return name_id

    def create_core_item(self, owning_collection, data:dict={}):
        url = self.dspaceresturl + f'core/items' +f'?owningCollection={owning_collection}'
        headers = self.headers
        headers['Content-Type'] = 'application/json'
        headers['Accept'] = 'application/json'

        payload = {
            "name": "Teste de submissao de arquivo",
            "metadata": data,
            "inArchive": True,
            "discoverable": True,
            "withdrawn": False,
            "type": "item"
            }
        response = requests.post(url, headers=self.headers, data=json.dumps(payload))
        response.json()
        return (response.json()).get('uuid')

    def create_bundle(self, item_uuid, name='ORIGINAL'):

        url_bundle =  self.dspaceresturl + f'core/items/{item_uuid}/bundles'
        headers = self.headers
        payload = {
            "name": name,
            "metadata": {}
        }
        response = requests.post(url_bundle, headers=self.headers, data=json.dumps(payload))
        return (response.json()).get('uuid')

    def upload_file_to_item(self, bundle_uuid):
        metadata = { "dc.description": [ { "value": "example file", "language": None, "authority": None, "confidence": -1, "place": 0 } ],
                    "dc.format": [ { "value": "application/pdf", "language": None, "authority": None, "confidence": -1, "place": 0 } ]}

        url = f'{self.dspaceresturl}core/bundles/{bundle_uuid}/bitstreams'

        file = ('pdf_file',open(r'C:\Users\faria\OneDrive\Documentos\ProfBio integration\ProfBio-integration\temp_files\pdf_file.pdf','rb'),'application/pdf')
        headers = self.headers
        headers.pop('Accept')
        headers.pop('Content-Type')
        headers.update({'Content-Encoding': 'gzip', 'User-Agent': self.USER_AGENT})
        files = {'file': file}
        properties = {'name': 'pdf_file.pdf', 'metadata': metadata, 'bundleName': 'ORIGINAL'}

        payload = {'properties': json.dumps(properties) + ';type=application/json'}
        response = requests.post(url, headers=self.headers, files=files, data=payload)
        response.json()

if __name__ == '__main__':
    dspace = Dspace()
    # status = dspace.get_status()
    # collections = dspace.get_collections()
    # collection_id = collections[0]['uuid']
    # license = dspace.get_license()
    # witem = dspace.create_workspace_items(collection_id)
    metadata= {
                "dc.contributor.author": [
                {
                    "value": "Joao Dias",
                    "language": "en",
                    "authority": None,
                    "confidence": -1
                }
                ],
                "dc.title": [
                {
                    "value": "Implementando a integração entre o OJS e o Dspace",
                    "language": "en",
                    "authority": None,
                    "confidence": -1
                }
                ],
                "dc.type": [
                {
                    "value": "Journal Article",
                    "language": "en",
                    "authority": None,
                    "confidence": -1
                }
                ]
            }
    #TODO Create insert functions
    item_id = dspace.create_core_item('9683e393-4c0f-4a2f-b8ca-c06df6e42dde', metadata)
    bundle_uuid = dspace.create_bundle(item_id, 'ORIGINAL')
    success = dspace.upload_file_to_item(bundle_uuid)



