import requests
from dotenv import load_dotenv
import os
import sys
import json
from loguru import logger
from constants.constants import LOGS_LEVEL

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), os.path.pardir)))

from constants.constants import TEMP_FILES, LOGS_PATH
load_dotenv()

logger.remove()
logger.add(LOGS_PATH,
           level=LOGS_LEVEL,
           mode='a',
           rotation='5 MB'
           )


class Dspace:
    """
    A class to interact with the DSpace REST API.

    Attributes:
        dspaceresturl (str): The base URL for the DSpace REST API.
        username (str): The username for DSpace authentication.
        password (str): The password for DSpace authentication.
        csrf (str): The CSRF token for DSpace.
        csrf_cookies (str): The CSRF cookies for DSpace.
        bearer (str): The bearer token for DSpace.
        headers (dict): The headers for HTTP requests.
        USER_AGENT (str): The user agent string for HTTP requests.
    """

    def __init__(self):
        """
        Initializes the Dspace class, sets up authentication, and retrieves CSRF token and bearer token.
        """
        logger.debug('Initializing DSPACE class.')
        self.dspaceresturl = os.getenv('DSPACE')
        self.username = os.getenv('DSPACE_user')
        self.password = os.getenv('DSPACE_pass')
        self.csrf, self.csrf_cookies = self.get_csrf()
        self.bearer = self.auth()
        self.headers = {'X-XSRF-TOKEN': self.csrf,
                        'Authorization': self.bearer,
                        'Cookie': self.csrf_cookies}

        logger.success('Dspace class initiated.')

        self.USER_AGENT = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.3'

    def get_bearer(self, auth_response):
        """
        Extracts the bearer token from the authentication response.

        Args:
            auth_response (requests.Response): The response from the authentication request.

        Returns:
            str: The bearer token.
        """
        return auth_response.headers['Authorization'].split(' ')[1]

    def auth(self):
        """
        Authenticates with the DSpace API and retrieves the bearer token.

        Returns:
            str: The bearer token if authentication is successful, None otherwise.
        """
        url = self.dspaceresturl + 'authn/login'
        payload = f'user={self.username}&password={self.password}'
        headers = {'X-XSRF-TOKEN': self.csrf,
                   'Cookie': self.csrf_cookies}
        headers['Content-Type'] = 'application/x-www-form-urlencoded'
        response = requests.post(url, headers=headers, data=payload)
        if response.status_code == 200:
            try:
                bearer = self.get_bearer(response)
                logger.success('Auth token collected.')
            except Exception as e:
                bearer = None
                logger.error(f'Invalid Auth token. {e}')
            return bearer
        else:
            logger.error(f'Auth request failed. Status:{response.status_code}')
            return None

    def get_csrf(self):
        """
        Retrieves the CSRF token and cookies from the DSpace API.

        Returns:
            tuple: A tuple containing the CSRF token and cookies.
        """
        url = self.dspaceresturl + 'security/csrf'
        response = requests.get(url, headers={}, data={})
        xsrf = None
        csrf_cookies = None
        if response.status_code == 204:
            try:
                xsrf = response.headers['DSPACE-XSRF-TOKEN']
                csrf_cookies = response.headers['Set-Cookie'].split(';')[0]
                logger.success('CSRF and Cookie collected.')
            except Exception as e:
                logger.error(f'Failed to collect CSRF. {e}')
        else:
            logger.critical(f'CSRF request failed. Status:{response.status_code}')
        return xsrf, csrf_cookies

    def get_collections(self):
        """
        Retrieves all collections from the DSpace API.

        Returns:
            list: A list of collections.
        """
        url = self.dspaceresturl + 'core/collections'
        response = requests.get(url, headers=self.headers, data={})
        if response.status_code == 200:
            r_json = response.json()
            n_pages = r_json['page']['totalPages']
            collections = r_json['_embedded']['collections']
            for page in (range(0, n_pages)):
                response = requests.get(url + f'?page={page}', headers=self.headers, data={})
                if response.status_code == 200:
                    r_json = response.json()
                    collections.extend(r_json['_embedded']['collections'])
                    logger.success('Collection pages collected.')
                else:
                    logger.error(f'Failed request collections pages. Status:{response.status_code}')
        else:
            logger.error(f'Failed request collections. Status:{response.status_code}')
        return collections

    def get_workspace_item(self, id=None):
        """
        Retrieves workspace items from the DSpace API.

        Args:
            id (int, optional): The ID of the workspace item to retrieve. If None, retrieves all workspace items.

        Returns:
            dict: The workspace item(s) data.
        """
        if id:
            url = self.dspaceresturl + f'submission/workspaceitems/{id}'
        else:
            url = self.dspaceresturl + f'submission/workspaceitems'

        response = requests.get(url, headers=self.headers)
        if response.status_code == 200:
            logger.success(f'Workspace item {id if id else "all"} collected.')
            return response.json()
        else:
            logger.error(f'Failed to get workspace item {id if id else "all"}. Status code: {response.status_code}')
            return None

    def get_external_sources(self):
        """
        Retrieves external sources from the DSpace API.

        Returns:
            dict: The external sources data.
        """
        url = self.dspaceresturl + 'integration/externalsources'
        response = requests.get(url, headers=self.headers)
        if response.status_code == 200:
            logger.success('External sources collected.')
            return response.json()
        else:
            logger.error(f'Failed to collect external sources. Status code: {response.status_code}')
            return None

    def get_status(self):
        """
        Retrieves the authentication status from the DSpace API.

        Returns:
            dict: The authentication status data.
        """
        url = self.dspaceresturl + 'authn/status'
        response = requests.get(url, headers=self.headers)
        if response.status_code == 200:
            auth_status = response.json()
            if not auth_status.get('authenticated'):
                logger.error('Authentication failed.')
                return None
            logger.success('Auth status retrieved.')
            return response
        else:
            logger.error(f'Failed to get auth status. Status:{response.status_code}')
            return None

    def get_license(self):
        """
        Grants a license for a workspace item.

        Returns:
            dict: The response data from the license grant request.
        """
        url = self.dspaceresturl + f"submission/workspaceitems/"
        headers = self.headers
        headers['Content-Type'] = 'application/json'
        payload = [{"op": "add", "path": "/sections/license/granted", "value": True}]
        response = requests.patch(url, headers=headers, data=json.dumps(payload))
        if response.status_code == 200:
            logger.success('License granted.')
            return response.json()
        else:
            logger.error(f'Failed to grant license. Status: {response.status_code}')
            return {"error": f"Failed to grant license. Status: {response.status_code}", "details": response.text}

    def create_workspace_items(self, id, title):
        """
        Creates a workspace item in a specified collection.

        Args:
            id (int): The ID of the collection.
            title (str): The title of the workspace item.

        Returns:
            dict: The response data from the workspace item creation request.
        """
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
        """
        Retrieves the names and IDs of all collections.

        Returns:
            dict: A dictionary with collection names as keys and collection IDs as values.
        """
        collections = self.get_collections()
        name_id = {}
        for col in collections:
            name_id[col['name']] = col['id']
        return name_id

    def create_core_item(self, owning_collection, data: dict = {}):
        """
        Creates a core item in a specified collection.

        Args:
            owning_collection (int): The ID of the owning collection.
            data (dict): The metadata for the core item.

        Returns:
            str: The UUID of the created core item.
        """
        url = self.dspaceresturl + f'core/items' + f'?owningCollection={owning_collection}'
        headers = self.headers
        headers['Content-Type'] = 'application/json'
        headers['Accept'] = 'application/json'

        payload = {
            "name": data['dc.title'][0]['value'],
            "metadata": data,
            "inArchive": True,
            "discoverable": True,
            "withdrawn": False,
            "type": "item"
        }
        try:
            response = requests.post(url, headers=headers, data=json.dumps(payload))
            response_json = response.json()
            item_uuid = response_json.get('uuid')
            logger.success(f'Core item created with UUID: {item_uuid}.')
            return item_uuid
        except Exception as e:
            logger.error(f'Failed to create core item. Error: {e}')
            return None

    def create_bundle(self, item_uuid, name='ORIGINAL'):
        """
        Creates a bundle for a specified core item.

        Args:
            item_uuid (str): The UUID of the core item.
            name (str, optional): The name of the bundle. Defaults to 'ORIGINAL'.

        Returns:
            str: The UUID of the created bundle.
        """
        url_bundle = self.dspaceresturl + f'core/items/{item_uuid}/bundles'
        headers = self.headers
        payload = {
            "name": name,
            "metadata": {}
        }

        try:
            response = requests.post(url_bundle, headers=headers, data=json.dumps(payload))
            bundle_uuid = response.json().get('uuid')
            logger.success(f'Bundle created with UUID: {bundle_uuid}.')
            return bundle_uuid
        except Exception as e:
            logger.error(f'Failed to create bundle for item {item_uuid}. Error: {e}')
            return None

    def upload_file_to_item(self, bundle_uuid, file, file_metadata={}):
        """
        Uploads a file to a specified bundle.

        Args:
            bundle_uuid (str): The UUID of the bundle.
            file (dict): The file data, including 'name', 'path', and 'mimetype'.
            file_metadata (dict, optional): The metadata for the file. Defaults to {}.

        Returns:
            dict: The response data from the file upload request.
        """
        url = f'{self.dspaceresturl}core/bundles/{bundle_uuid}/bitstreams'
        file_upload = (
            file['name'],
            open(f"{file['path']}", 'rb'),
            file['mimetype'])
        headers = self.headers
        if headers.get('Accept', None):
            headers.pop('Accept')
        if headers.get('Content-Type', None):
            headers.pop('Content-Type')
        headers.update({'Content-Encoding': 'gzip', 'User-Agent': self.USER_AGENT})
        files = {'file': file_upload}
        properties = {'name': file['name'], 'metadata': file_metadata, 'bundleName': 'ORIGINAL'}
        payload = {'properties': json.dumps(properties) + ';type=application/json'}
        try:
            # TODO: prepare this upload for larger files
            response = requests.post(url, headers=headers, files=files, data=payload)
            response_json = response.json()
            logger.success(f'File {file["name"]} uploaded to bundle {bundle_uuid}.')
            return response_json
        except Exception as e:
            logger.error(f'Failed to upload file {file["name"]} to bundle {bundle_uuid}. Error: {e}')
            return None

    def get_categorys_uuids(self, categories):
        """
        Retrieves the UUIDs of specified categories.

        Args:
            categories (list): A list of category names.

        Returns:
            list: A list of category UUIDs.
        """
        all_collections = self.get_collections_names()
        ids = []
        for category in categories:
            try:
                ids.append(all_collections[category])
            except Exception as e:
                logger.error(f'Failed to find category {category} in collections. Error: {e}')
                continue
        return ids


if __name__ == '__main__':
    pass