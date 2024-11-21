import os
import sys
from loguru import logger
from datetime import datetime

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), os.path.pardir)))

from classes.ojs import OJS
from classes.dspace_app import Dspace
from classes.reports import ReportPDF

import utils.tools as tool
import utils.front as front
from constants.constants import TEMP_FILES, LOGS_LEVEL, LOGS_PATH
import mimetypes

logger.remove()
logger.add(LOGS_PATH,
           level=LOGS_LEVEL,
           mode='a',
           rotation='5 MB'
           )


def ojs_flow(streamlit=False):
    try:
        progress = front.progress_bar(streamlit, None, 0)
        tool.clear_temp_files()
        logger.info('OJS flow init')
        report = ReportPDF()
        report.delete_old_reports()
        ojs = OJS()

        progress = front.progress_bar(streamlit, progress, 10)
        actual_perc = 10
        report.create_title()
        report.create_subtitle(len(ojs.submissions['items']))


        submission_status_dict = ojs.separate_submissions_by_status()
        tool.save_this_run(submission_status_dict)
        tool.maintain_only_scheduled_subs_in_registry(submission_status_dict)

        perc = tool.submissions_to_percentual(len(ojs.submissions['items']))


        for status, submissions in submission_status_dict.items():
            for sub in submissions:
                try:
                    actual_perc += perc
                    progress = front.progress_bar(streamlit, progress, actual_perc)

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
                                metadata = tool.collect_publication_info(publication, [])
                                linelist = tool.build_report_text(sub, status, metadata)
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
                                    file['name'] = tool.acquire_title(file['name'])
                                    file['filename'] = tool.format_filename(file['name'])
                                    file['extension'] = mimetypes.guess_extension(file['mimetype'])
                                    file['name'] = ojs.download_file(file['url'], file['filename'])

                                metadata = tool.collect_publication_info(publication, files)
                                sub['metadata'] = metadata
                                linelist = tool.build_report_text(sub, status, metadata)
                                report.insert_submissions(linelist)

                                submitted = tool.check_if_has_been_uploaded(sub['submissionId'], files, sub['dateLastActivity'])
                                if not submitted:
                                    uploaded = dspace_flow(files, sub)
                                    if uploaded:
                                        tool.register_uploaded_submission(sub['submissionId'], files, sub['dateLastActivity'])
                                        logger.success('Submission uploaded to DSPACE')
                                else:
                                    logger.info('Submission already uploaded to DSPACE')
                            except Exception as e:
                                logger.error(f"Failed to process SCHEDULED submissions: {e}")
                            pass

                        case 'PUBLISHED':
                            try:
                                # TODO: COnsiderar nao escrever nos relatorios as publicadas (por que vao ser um valor cumulativo / talvez apenas as do ultimo periodo (mes))
                                if not report.subtitle_created.get('PUBLISHED', False):
                                    report.create_submissions_subtitle("Publicações Concluídas:")
                                    report.subtitle_created['PUBLISHED'] = True
                                metadata = tool.collect_publication_info(publication, [])
                                linelist = tool.build_report_text(sub, status, metadata)
                                report.insert_submissions(linelist)
                            except Exception as e:
                                logger.error(f"Failed to process PUBLISHED submissions: {e}")
                            pass

                        case 'DECLINED':
                            try:
                                if not report.subtitle_created.get('DECLINED', False):
                                    report.create_submissions_subtitle("Publicações Rejeitadas:")
                                    report.subtitle_created['DECLINED'] = True
                                linelist = tool.build_report_text(sub, status, metadata)
                                report.insert_submissions(linelist)
                            except Exception as e:
                                logger.error(f"Failed to process DECLINED submissions: {e}")
                            pass

                        case _:
                            pass

                except Exception as e:
                    logger.error(f"Failed to process submission {sub.get('submissionId')}: {e}")
                    continue

        report_name = report.save_pdf()
        progress = front.progress_bar(streamlit, progress, 100)
        return report_name

    except Exception as e:
        logger.error(f"General erros OJS Flow: {e}")

def dspace_flow(files, submission):
    logger.info('Dspace flow init')
    dspace = Dspace()
    dc_metadata = tool.build_metadata(submission['metadata'])
    try:
        category_uuids = dspace.get_categorys_uuids(submission['categoryNames'])
        for category_uuid in category_uuids:
            item_id = dspace.create_core_item(category_uuid, dc_metadata)
            bundle_uuid = dspace.create_bundle(item_id, 'ORIGINAL')
            file_metadata = dc_metadata
        for file in files:
            logger.debug(f"Managing file {file['name']}")
            file['path'] = os.path.join(TEMP_FILES, f"{file['name']}")
            file_metadata['dc.title'][0]['value'] = file['name']
            try:
                success = dspace.upload_file_to_item(bundle_uuid, file, file_metadata)
                tool.delete_file(file['path'])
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
    return success

if __name__ == '__main__':
    ojs_flow()