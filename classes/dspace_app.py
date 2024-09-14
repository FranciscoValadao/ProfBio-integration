import requests
from dotenv import load_dotenv
import os

load_dotenv()

class Dspace:
    def __init__(self):
        self.dspaceresturl = os.getenv('DSPACE')
        self.username = os.getenv('DSPACE_user')
        self.password = os.getenv('DSPACE_pass')

    def get_csrf(self):
        url = self.dspaceresturl + 'api/security/csrf'
        headers = {}
        payload = {}
        response = requests.request("GET", url, headers=headers, data=payload)
        if response.status_code == 204:
            xsrf = response.headers['DSPACE-XSRF-TOKEN']
        else:
            xsrf = None
            #TODO Create erros logs
        self.csrf = xsrf
        self.csrf_cookies = response.headers['Set-Cookie'].split(';')[0]
        return xsrf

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
            self.bearer = response.headers['Authorization'].split(' ')[1]
        else:
            #TODO Create erros logs
            self.bearer = None
        return response

if __name__ == '__main__':
    dspace = Dspace()
    xsrf = dspace.get_csrf()
    auth = dspace.auth()
    #TODO Create insert functions
