import os
import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), os.path.pardir)))

from classes.ojs import OJS
from classes.dspace_app import Dspace
from utils.tools import collect_publication_info, format_filename, build_metadata, get_file_mimetype
from utils.constants import TEMP_FILES

def ojs_flow():
    publication_dict = dict()
    ojs = OJS()
    submission_status_dict = ojs.separate_submissions_by_status()
    for status, submissions in submission_status_dict.items():
        for sub in submissions:
            publication_id = sub.get('id')
            submission_id = sub.get('submissionId')
            publication = ojs.get_publication(publication_id, submission_id)
            metadata = collect_publication_info(publication)
            filename = format_filename(metadata['dc.title'])
            categories = sub['categoryIds']
            for cat in categories:
                cat_name = ojs.categories[cat]
                if 'categoryNames' not in sub:
                    sub['categoryNames'] = [cat_name]
                else:
                    sub['categoryNames'].append(cat_name)

            sub['metadata'] = metadata
            match status:
                case 'QUEUED':
                    file_id = ojs.get_submission_file_id(submission_id)
                    url_download = ojs.get_submission_file_url(file_id, submission_id)
                    ojs.download_file(url_download, filename)
                    #TODO update relatorio
                    dspace_flow(filename, sub)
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

def dspace_flow(filename, submission):
    dspace = Dspace()
    dc_metadata = build_metadata(submission['metadata'])
    category_uuids = dspace.get_categorys_uuids(submission['categoryNames'])
    for category_uuid in category_uuids:
        item_id = dspace.create_core_item(category_uuid, dc_metadata)
        bundle_uuid = dspace.create_bundle(item_id, 'ORIGINAL')
        filepath = os.path.join(TEMP_FILES, filename)
        mimetype = get_file_mimetype(filepath)
        file_metadata = dc_metadata
        success = dspace.upload_file_to_item(bundle_uuid, filename, filepath, mimetype, file_metadata)
    pass

if __name__ == '__main__':
    ojs_flow()