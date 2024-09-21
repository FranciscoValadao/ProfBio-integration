import requests
from dotenv import load_dotenv
import os
import json

load_dotenv()

class Dspace:
    def __init__(self):
        self.dspaceresturl = os.getenv('DSPACE')
        self.username = os.getenv('DSPACE_user')
        self.password = os.getenv('DSPACE_pass')
        self.csrf, self.csrf_cookies = self.get_csrf()
        auth_response = self.auth()
        self.bearer = self.get_bearer(auth_response)
        self.headers = {'X-XSRF-TOKEN': self.csrf,
                   'Authorization': self.bearer,
                   'Cookie':self.csrf_cookies}

    def auth(self):
        url = self.dspaceresturl + 'api/authn/login'
        payload = f'user={self.username}&password={self.password}'
        headers = {'X-XSRF-TOKEN': self.csrf,
                   'Cookie':self.csrf_cookies}
        headers['Content-Type'] = 'application/x-www-form-urlencoded'
        response = requests.post(url, headers=headers, data=payload)
        if response.status_code == 200:
            return response
        else:
            #TODO Create error logs
            ...

    def get_csrf(self):
        url = self.dspaceresturl + 'api/security/csrf'
        response = requests.get(url, headers={}, data={})
        if response.status_code == 204:
            xsrf = response.headers['DSPACE-XSRF-TOKEN']
        else:
            xsrf = None
            #TODO Create erros logs
        csrf_cookies = response.headers['Set-Cookie'].split(';')[0]
        return xsrf, csrf_cookies

    def get_bearer(self, auth_response):
        return auth_response.headers['Authorization'].split(' ')[1]

    def get_collections(self):
        url = self.dspaceresturl + 'api/core/collections'
        response = requests.get(url, headers=self.headers, data={})
        r_json = response.json()
        n_pages = r_json['page']['totalPages']
        collections = r_json['_embedded']['collections']
        for page in (range(1, n_pages)):
            response = requests.get(url + f'?page={page}', headers=self.headers, data={})
            r_json = response.json()
            collections.extend(r_json['_embedded']['collections'])
        return collections

    def get_workspace_item(self, id=None):
        if id:
            url = self.dspaceresturl + f'api/submission/workspaceitems/{id}'
        else:
            url = self.dspaceresturl + f'api/submission/workspaceitems'
        response = requests.get(url, headers=self.headers)
        return response.json()

    def get_external_sources(self):
        url = self.dspaceresturl + 'api/integration/externalsources'
        response = requests.get(url, headers=self.headers)
        return response.json()

    def get_status(self):
        url = self.dspaceresturl + 'api/authn/status'
        response = requests.get(url, headers=self.headers)
        if response.status_code != 200:
            raise Exception(f'Failed to get auth status: {response.status_code}: {response.text}')
            #TODO Create Logs
        auth_status = response.json()
        if not auth_status.get('authenticated'):
            raise Exception('Authentication failed.')
            #TODO Create Logs
        return response

    def get_license(self):
        url = self.dspaceresturl + f"api/submission/workspaceitems/"
        headers = self.headers
        headers['Content-Type'] = 'application/json'
        payload = [{"op": "add",
                "path": "/sections/license/granted",
                "value": True}]
        response = requests.patch(url, headers=headers, data=json.dumps(payload))
        if response.status_code == 200:
            return response.json()
        else:
            return {"error": f"Falha ao conceder licença. Código de status: {response.status_code}", "details": response.text}

    def create_workspace_items(self, id):
        url = self.dspaceresturl + f'api/submission/workspaceitems?owningCollection={id}'
        with open(r'C:/Users/JoãoDias/Documents/ps/ProfBio-integration/dspace_test_file.pdf', 'rb') as f:
            files = {
                'file': ('dspace_test_file.pdf', f, 'application/pdf')
            }
            payload = {"op": "add",
                "path": "/sections/license",
                "value": True}
            response = requests.post(url, headers=self.headers,data=payload, files=files)
        return response.json()

if __name__ == '__main__':
    dspace = Dspace()
    status = dspace.get_status()
    collections = dspace.get_collections()
    collection_id = collections['_embedded']['collections'][0]['uuid']
    #license = dspace.get_license()
    witem = dspace.create_workspace_items(collection_id)
    #TODO Create insert functions

