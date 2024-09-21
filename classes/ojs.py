import requests
from dotenv import load_dotenv
import os
import json

load_dotenv()

class OJS:
    def __init__(self):
        self.OJSresturl = os.getenv('OJS')
        self.username = os.getenv('OJS_user')
        self.password = os.getenv('OJS_pass')
        self.auth= os.getenv('OJS_key')

    def get_submissions(self):
        url = self.OJSresturl + '/revista/api/v1/submissions'
        headers={"Authorization": self.auth}
        response = requests.request("GET", url, headers=headers)
        return response.json()

if __name__ == '__main__':
    OJS = OJS()
    response = OJS.get_submissions()
