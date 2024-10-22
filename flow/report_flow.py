import os
import sys
from loguru import logger
from datetime import datetime

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), os.path.pardir)))

from classes.ojs import OJS
from classes.dspace_app import Dspace
from classes.reports import ReportPDF

from utils.tools import collect_publication_info, format_filename, build_metadata, delete_file, conv_stage_id_to_name, build_report_text
from utils.constants import TEMP_FILES, LOGS_LEVEL
import mimetypes

logger.add('logs.txt',
           level=LOGS_LEVEL,
           mode='a',
           rotation='5 MB'
           )


def ojs_flow():
    try:
        logger.info('OJS flow init')
        report = ReportPDF()
        ojs = OJS()

        report.create_title()
        report.create_subtitle(len(ojs.submissions['items']))

        submission_status_dict = ojs.separate_submissions_by_status()
        for status, submissions in submission_status_dict.items():
            for sub in submissions:
                try:
                    publication_id = sub.get('id')
                    submission_id = sub.get('submissionId')
                    publication = ojs.get_publication(publication_id, submission_id)
                    sub_categories = sub['categoryIds']
                    for cat in sub_categories:
                        try:
                            cat_name = ojs.categories[cat]
                            if 'categoryNames' not in sub:
                                sub['categoryNames'] = [cat_name]
                            else:
                                sub['categoryNames'].append(cat_name)
                        except KeyError as e:
                            logger.error(f"categoryName error: {e}")
                            continue

                    match status:
                        case 'QUEUED':
                            try:
                                if not report.subtitle_created.get('QUEUED', False):
                                    report.create_submissions_subtitle("Publicações em fila:")
                                    report.subtitle_created['QUEUED'] = True
                                metadata = collect_publication_info(publication, [])
                                linelist = build_report_text(sub, status, metadata)
                                report.insert_submissions(linelist)
                            except Exception as e:
                                logger.error(f"Failed to process QUEUED submissions: {e}")
                            pass

                        case 'SCHEDULED':
                            try:
                                if not report.subtitle_created.get('SCHEDULED', False):
                                    report.create_submissions_subtitle("Publicações agendadas:")
                                    report.subtitle_created['SCHEDULED'] = True

                                files = ojs.get_galleys_files(sub)
                                for file in files:
                                    file['name'] = file['name']['pt_BR']
                                    file['filename'] = format_filename(file['name'])
                                    file['extension'] = mimetypes.guess_extension(file['mimetype'])
                                    file['name'] = ojs.download_file(file['url'], file['filename'])

                                metadata = collect_publication_info(publication, files)
                                sub['metadata'] = metadata

                                linelist = build_report_text(sub, status, metadata)
                                report.insert_submissions(linelist)

                                #TODO Caso o fluxo do dspace retorne positivo, criar tag na submissao no ojs (talvez usar o urlRemote) indicando que o upload já foi feito
                                #TODO Verificar tag de submissao no ojs para evitar duplicidade de uploads
                                # dspace_flow(files, sub) #TODO receber o status do upload
                            except Exception as e:
                                logger.error(f"Failed to process SCHEDULED submissions: {e}")
                            pass

                        case 'PUBLISHED':
                            try:
                                if not report.subtitle_created.get('PUBLISHED', False):
                                    report.create_submissions_subtitle("Publicações Concluídas:")
                                    report.subtitle_created['PUBLISHED'] = True
                                linelist = build_report_text(sub, status, metadata)
                                report.insert_submissions(linelist)
                            except Exception as e:
                                logger.error(f"Failed to process PUBLISHED submissions: {e}")
                            pass

                        case 'DECLINED':
                            try:
                                if not report.subtitle_created.get('DECLINED', False):
                                    report.create_submissions_subtitle("Publicações Rejeitadas:")
                                    report.subtitle_created['DECLINED'] = True
                                linelist = build_report_text(sub, status, metadata)
                                report.insert_submissions(linelist)
                            except Exception as e:
                                logger.error(f"Failed to process DECLINED submissions: {e}")
                            pass

                        case _:
                            pass

                except Exception as e:
                    logger.error(f"Failed to process submission {sub.get('submissionId')}: {e}")
                    continue

        report.save_pdf()

    except Exception as e:
        logger.error(f"General erros OJS Flow: {e}")

def dspace_flow(files, submission):
    logger.info('Dspace flow init')
    dspace = Dspace()
    dc_metadata = build_metadata(submission['metadata'])
    try:
        category_uuids = dspace.get_categorys_uuids(submission['categoryNames'])
        for category_uuid in category_uuids:
            item_id = dspace.create_core_item(category_uuid, dc_metadata)
            bundle_uuid = dspace.create_bundle(item_id, 'ORIGINAL')
            file_metadata = dc_metadata
        for file in files:
            logger.debug(f'Managing file {file['name']}')
            file['path'] = os.path.join(TEMP_FILES, f"{file['name']}")
            file_metadata['dc.title'][0]['value'] = file['name']
            try:
                success = dspace.upload_file_to_item(bundle_uuid, file, file_metadata)
                delete_file(file['path'])
                logger.success(f'File uploaded.')
            except Exception as e:
                publication_id = submission.get('id')
                submission_id = submission.get('submissionId')
                logger.error(f"""Manage file error: {e}\n
                             Publication: {publication_id}\n
                             Submission: {submission_id}""")

            #TODO Tratar casos em que o upload falha
    except Exception as e:
        logger.error(f'Dspace flow error: {e}')
        raise e
    pass
    #TODO retornar o status do upload para o fluxo principal
    return success

if __name__ == '__main__':
    ojs_flow()