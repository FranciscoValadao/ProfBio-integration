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

    def get_csrf(self):
        url = self.dspaceresturl + 'api/security/csrf'
        response = requests.request("GET", url, headers={}, data={})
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
        url = self.dspaceresturl + '/api/core/collections'
        headers = {
            'DSPACE-XSRF-TOKEN': self.csrf,
            'Authorization': self.bearer
            }

        response = requests.request("GET", url, headers=headers, data={})
        return response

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

        response = requests.request("GET", url, headers=headers)
        return response

    def auth(self):
        url = self.dspaceresturl + 'api/authn/login'

        payload = f'user={self.username}&password={self.password}'
        headers = {
        'X-XSRF-TOKEN': self.csrf,
        'Content-Type': 'application/x-www-form-urlencoded',
        'Cookie': self.csrf_cookies
        }

        response = requests.request("POST", url, headers=headers, data=payload)
        if response.status_code == 200:
            return response
        else:
            #TODO Create error logs
            ...

    def get_bearer(self, auth_response):
        return auth_response.headers['Authorization'].split(' ')[1]

if __name__ == '__main__':
    dspace = Dspace()
    #TODO Create insert functions
