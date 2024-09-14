import requests
from dotenv import load_dotenv
import os

load_dotenv()

class Dspace:
    def __init__(self):
        self.__dspaceresturl = os.getenv('DSPACE')
        self.__username = os.getenv('DSPACE_user')
        self.__password = os.getenv('DSPACE_pass')

    def auth(self, url):
        url = f"https://{url}/server/api/authn/login"

        payload = 'user=dspacedemo%2Badmin%40gmail.com&password=dspace'
        headers = {
        'X-XSRF-TOKEN': '{csrf-token}',
        'Content-Type': 'application/x-www-form-urlencoded'
        }

        response = requests.request("POST", url, headers=headers, data=payload)

        print(response.text)