import os
import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), os.path.pardir)))

from classes.ojs import OJS
from classes.dspace_app import Dspace
from utils.tools import collect_publication_info

def ojs_flow():
    publication_dict = dict()
    ojs = OJS()
    ojs.get_submissions()
    submission_status_dict = ojs.separate_submissions_by_status()
    for status, submissions in submission_status_dict.items():
        for sub in submissions:
            publication_id = sub.get('id')
            submission_id = sub.get('submissionId')
            publication = ojs.get_publication(publication_id, submission_id)
            metadata = collect_publication_info(publication)
            sub['metadata'] = metadata
            match status:
                case 'QUEUED':
                    file_id = ojs.get_submission_file_id(submission_id)
                    url_download = ojs.get_submission_file_url(file_id, submission_id)
                    file = ojs.download_file(url_download)
                    pass
                case 'SCHEDULED':
                    #TODO: Create a function to add this to the report about scheduled publications
                    pass
                case 'PUBLISHED':
                    #TODO: Create a function to send the publication to Dspace and then report as published and saved on DSPACE
                    pass
                case 'DECLINED':
                    #TODO: Create a function to add this to the report about declined publications with the reason
                    pass
                case _:
                    pass

if __name__ == '__main__':
    ojs_flow()