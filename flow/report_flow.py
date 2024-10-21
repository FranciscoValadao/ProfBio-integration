import os
import sys
from loguru import logger
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), os.path.pardir)))

logger.add('logs.txt',
           level='WARNING',
           mode='a',
           rotation='5 MB'
           )

from classes.ojs import OJS
from classes.dspace_app import Dspace
from classes.reports import ReportPDF

from utils.tools import collect_publication_info, format_filename, build_metadata, delete_file
from utils.constants import TEMP_FILES
import mimetypes


def ojs_flow():
    #TODO Adicionar tratamento de exceções
    report = ReportPDF()
    ojs = OJS()

    report.create_title()
    report.create_subtitle(len(ojs.submissions['items']))

    submission_status_dict = ojs.separate_submissions_by_status()
    for status, submissions in submission_status_dict.items():
        for sub in submissions:
            publication_id = sub.get('id')
            submission_id = sub.get('submissionId')
            publication = ojs.get_publication(publication_id, submission_id)
            sub_categories = sub['categoryIds']
            for cat in sub_categories:
                cat_name = ojs.categories[cat]
                if 'categoryNames' not in sub:
                    sub['categoryNames'] = [cat_name]
                else:
                    sub['categoryNames'].append(cat_name)
            match status:

                case 'QUEUED':
                    if not report.subtitle_created.get('QUEUED', False):
                        report.create_submissions_subtitle("Publicações em fila:")
                        report.subtitle_created['QUEUED'] = True
                    #TODO Criar o texto do report para submissoes em fila
                    pass

                case 'SCHEDULED':
                    if not report.subtitle_created.get('SCHEDULED', False):
                        report.create_submissions_subtitle("Publicações agendadas:")
                        report.subtitle_created['SCHEDULED'] = True
                        pass
                    #TODO Criar o texto do report para submissoes agendadas

                    files = ojs.get_galleys_files(sub)
                    for file in files:
                        file['name'] = file['name']['pt_BR']
                        file['filename'] = format_filename(file['name'])
                        file['extension'] = mimetypes.guess_extension(file['mimetype'])
                        file['name'] = ojs.download_file(file['url'], file['filename'])

                    metadata = collect_publication_info(publication, files)
                    sub['metadata'] = metadata
                    report.insert_submissions(f"{metadata['dc.title']}")
                    #TODO Caso o fluxo do dspace retorne positivo, criar tag na submissao no ojs indicando que o upload já foi feito
                    #TODO Verificar tag de submissao no ojs para evitar duplicidade de uploads
                    dspace_flow(files, sub)
                    pass

                case 'PUBLISHED':
                    if not report.subtitle_created.get('PUBLISHED', False):
                        report.create_submissions_subtitle("Publicações Concluídas:")
                        report.subtitle_created['PUBLISHED'] = True
                    pass
                    #TODO Criar o texto do report para submissoes publicadas


                case 'DECLINED':
                    if not report.subtitle_created.get('DECLINED', False):
                        report.create_submissions_subtitle("Publicações Rejeitadas:")
                        report.subtitle_created['DECLINED'] = True
                    pass
                    #TODO Criar o texto do report para submissoes rejeitadas


                case _:
                    pass

    report.save_pdf()

def dspace_flow(files, submission):
    dspace = Dspace()
    dc_metadata = build_metadata(submission['metadata'])
    try:
        category_uuids = dspace.get_categorys_uuids(submission['categoryNames'])
        for category_uuid in category_uuids:
            item_id = dspace.create_core_item(category_uuid, dc_metadata)
            bundle_uuid = dspace.create_bundle(item_id, 'ORIGINAL')
            file_metadata = dc_metadata
        for file in files:
            file['path'] = os.path.join(TEMP_FILES, f"{file['name']}")
            file_metadata['dc.title'][0]['value'] = file['name']
            success = dspace.upload_file_to_item(bundle_uuid, file, file_metadata)
            delete_file(file['path'])
            #TODO Tratar casos em que o upload falha
    except Exception as e:
        logger.error(f'Dspace flow error: {e}')
        #TODO Raise erro para o fluxo principal
    pass
    #TODO retornar o status do upload para o fluxo principal

if __name__ == '__main__':
    ojs_flow()