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
            url = self.dspaceresturl + f'/api/submission/workspaceitems/{id}'
        else:
            url = self.dspaceresturl + f'/api/submission/workspaceitems'

        headers = {
            'DSPACE-XSRF-TOKEN': self.csrf,
            'Cookie':self.csrf_cookies,
            'Authorization': self.bearer
            }
        response = requests.get(url, headers=self.headers)
        return response.json()

        response = requests.request("GET", url, headers=headers)
        response = requests.get(url, headers=self.headers)
        return response.json()
        response = requests.get(url, headers=self.headers)
        return response

    def auth(self):
        url = self.dspaceresturl + 'api/authn/login'

        payload = f'user={self.username}&password={self.password}'
        headers = {
        'X-XSRF-TOKEN': self.csrf,
        'Content-Type': 'application/x-www-form-urlencoded',
        'Cookie': self.csrf_cookies
        }

        headers = self.headers
        response = requests.patch(url, headers=headers, data=json.dumps(payload))
        if response.status_code == 200:
            return response.json()
        else:
            #TODO Create error logs
            ...

    def create_workspace_items(self):

        owning_collection = 'b161420b-5aeb-4df5-8eff-18d856610e09'
        url = self.dspaceresturl + f'api/submission/workspaceitems?owningCollection={owning_collection}'

        payload = json.dumps({
            "metadata": {
                "dc.title": [
                {
                    "value": "Título do teste"
                }
                ],
                "dc.description": [
                {
                    "value": "Descrição do teste"
                }
                ],
                "dc.type": [
                {
                    "value": "Texto"
                }
                ]
            },
            "collection": "b161420b-5aeb-4df5-8eff-18d856610e09"
            })

        headers = {
        'Content-Type': 'application/json',
        'X-XSRF-TOKEN': self.csrf,
        'Cookie': self.csrf_cookies,
        'Authorization': self.bearer
        }

        response = requests.request("POST", url, headers=headers, data=payload)
        return response

    def upload_pdf(self, id):
        url = self.dspaceresturl + f'api/submission/workspaceitems/{id}'
        headers = {
        'X-XSRF-TOKEN': self.csrf,
        'Cookie': self.csrf_cookies,
        'Authorization': self.bearer
        }
        with open(r'C:/Users/JoãoDias/Documents/ps/ProfBio-integration/dspace_test_file.pdf', 'rb') as f:
            files = {
                'file': ('dspace_test_file.pdf', f, 'application/pdf')
            }
            response = requests.request("POST", url, headers=headers, files=files)
        return response
            response = requests.post(url, headers=self.headers,data=payload, files=files)
        return response.json()

if __name__ == '__main__':
    dspace = Dspace()
    response = dspace.upload_pdf(4)
    #TODO Create insert functions
