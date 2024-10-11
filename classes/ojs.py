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
        headers={"Authorization": self.auth}
        response = requests.get(url, headers=headers)
        return response.json()

    def get_relevant_infos_from_submission(self, submissions):
        relevant_info = {}
        for sub in submissions['items']:
            new_id = sub['id']
            relevant_info[new_id] = {}
            relevant_info[new_id]['status'] = sub['statusLabel']
            relevant_info[new_id]['dateSubmitted'] = sub['dateSubmitted']
            relevant_info[new_id]['dateLastActivity'] = sub['dateLastActivity']
            relevant_info[new_id]['title'] = sub['publications'][0]['title']
            relevant_info[new_id]['subtitle'] = sub['publications'][0]['subtitle']
        return relevant_info
    
    def analyze_status(self, relevant_info):

        for sub in relevant_info:
            match sub['status']: #TODO verificar existencia de outros status e decidir o que fazer com eles
                case 'Em fila':
                    #TODO add to Agendado's list
                    ...
                case 'Aprovado':
                    #TODO collect_article()
                    #TODO collect_params()
                    ...
                case 'Recusado':
                    #TODO add to Recusado's list
                    ...
        ...

if __name__ == '__main__':
    OJS = OJS()
    submissions = OJS.get_submissions()
    relevant_info = OJS.get_relevant_infos_from_submission(submissions)