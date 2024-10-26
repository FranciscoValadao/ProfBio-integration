import os
import re
import mimetypes
from loguru import logger
from datetime import datetime, timedelta
from classes.sub_manager import SubmissionManager, RegisterRun
from constants.constants import TEMP_FILES

def collect_authors(authors: list):
    authors_and_contributors = {'dc.creator': '', 'dc.contributor': ''}
    for author in authors:
        for language, group in author.get('userGroupName', {}).items():
            match group:
                case 'Author' | 'Autor':
                    authors_and_contributors['dc.creator'] = author.get('fullName', '')
                    for language, name in author.get('familyName', {}).items():
                        authors_and_contributors['dc.creator'] += ' ' + name
                    for language, name in author.get('givenName', {}).items():
                        authors_and_contributors['dc.creator'] += ', ' + name
                    authors_and_contributors['dc.publisher'] = author.get('affiliation', {})
                case 'Editor':
                    authors_and_contributors['dc.contributor'] = author.get('fullName', '')
                    for language, name in author.get('familyName', {}).items():
                        authors_and_contributors['dc.contributor'] += ' ' + name
                    for language, name in author.get('givenName', {}).items():
                        authors_and_contributors['dc.contributor'] += ', ' + name
                case 'Co-Author' | 'Co-Autor':
                    authors_and_contributors['dc.contributor'] += author.get('fullName', '')
                    for language, name in author.get('familyName', {}).items():
                        authors_and_contributors['dc.contributor'] += ' ' + name
                    for language, name in author.get('givenName', {}).items():
                        authors_and_contributors['dc.contributor'] += ', ' + name
    return authors_and_contributors

def acquire_title(full_title: dict):
    keys = full_title.keys()
    for key in keys:
        title = full_title.get(key, '')
        if title:
            return title
    return title

def collect_publication_info(publication_data: dict, files):
    """Function to collect dublincore metadata from the publication dictionary

    Args:
        publication (dict): https://docs.pkp.sfu.ca/dev/api/ojs/3.4#tag/Submissions-Publications/paths/~1submissions~1%7BsubmissionId%7D~1publications/post
    """
    # metadata_list = ['title', 'creator', 'subject', 'description', 'publisher', 'contributor','date',
    #                 'type', 'format', 'identifier', 'source', 'language', 'relation', 'coverage', 'rights']

    dublincore = {}

    dublincore['dc.title'] = acquire_title((publication_data.get('fullTitle', {})))
    creator_publisher_contributors = collect_authors(publication_data.get('authors', []))
    dublincore.update(creator_publisher_contributors)
    dublincore['dc.subject'] = publication_data.get('keywords', {})
    dublincore['dc.description.abstract'] = publication_data.get('subjects', {})
    dublincore['dc.date.issued'] = publication_data.get('datePublished', '')
    dublincore['dc.type'] = publication_data.get('type', {})
    dublincore['dc.format'] = [file['mimetype'] for file in files]
    dublincore['dc.identifier'] = publication_data.get('doiObject', '')
    dublincore['dc.source'] = publication_data.get('source', {})
    dublincore['dc.language'] = publication_data.get('languages', {})
    dublincore['dc.relation'] = publication_data.get('source', {})
    dublincore['dc.coverage.spatial'] = publication_data.get('categoryIds', [])
    dublincore['dc.rights'] = publication_data.get('copyrightHolder', {})
    return dublincore

def create_single_metadata(item, language=None, place=-1):
    if language == 'pt_BR':
        place = 0
    if not language:
        language = 'pt_BR'

    mtd ={
            "value":str(item),
            "language":language,
            "authority":None,
            "confidence":-1,
            "place":place
            }
    return mtd

def build_metadata(data: dict):
    metadata = {}
    for key, item in data.items():
        if isinstance(item, dict):
            for subkey, subitem in item.items():
                if isinstance(subitem, list):
                    mtd_list = []
                    place = -1
                    for subsubitem in subitem:
                        single_mtd = create_single_metadata(subsubitem, language=subkey, place=place)
                        mtd_list.append(single_mtd)
                        place+=1
                    metadata.update({key:mtd_list})
                else:
                    single_mtd = create_single_metadata(subitem, language=subkey, place=0)
                    metadata.update({key:[single_mtd]})
        else:
            if isinstance(item, list):
                mtd_list = []
                place = -1
                for subitem in item:
                    single_mtd = create_single_metadata(subitem, place=place)
                    mtd_list.append(single_mtd)
                    place+=1
                metadata.update({key:mtd_list})
            else:
                single_mtd = create_single_metadata(item, place=0)
                metadata.update({key:[single_mtd]})
    return metadata

def format_filename(text: str, lowercase: bool = True) -> str:
    text = re.sub(r'[<>:"/\\|?*]', '_', text)
    text = re.sub(r'\s+', '_', text.strip())
    text = re.sub(r'[^\x00-\x7F]', '', text)
    if lowercase:
        text = text.lower()
    return text[:200]

def delete_file(filepath):
    try:
        if os.path.exists(filepath):
            os.remove(filepath)
            filename = filepath.split('\\')[-1]
            logger.info(f"File '{filename}' deleted.")
        else:
            logger.warning(f"File '{filepath}' not found.")
    except Exception as e:
        logger.error(f"Error while deleting file: {e}")

def conv_stage_id_to_name(stage_id: int):
    match stage_id:
        case 1:
            stage_name = 'Submissão Inicial'
        case 3:
            stage_name = 'Aguardando avaliação'
        case 4:
            stage_name = 'Aguardando edição'
        case 5:
            stage_name = 'Aguardando agendamento para publicação'
        case _:
            stage_name = 'Estágio desconhecido'
    return stage_name

def adjust_datetime(datetime_str):
    # Convert string to datetime object
    dt = datetime.strptime(datetime_str, '%Y-%m-%d %H:%M:%S')
    # Subtract three hours
    adjusted_dt = dt - timedelta(hours=3)
    # Convert back to string
    adjusted_datetime_str = adjusted_dt.strftime('%d-%m-%Y %H:%M:%S')
    return adjusted_datetime_str

def break_text(text: str, max_length: int = 78):
    words = text.split()
    lines = []
    line = ''
    for word in words:
        if len(line) + len(word) <= max_length:
            line += word + ' '
        else:
            lines.append(line)
            line = '    ' + word + ' '
    lines.append(line)
    return lines


def build_report_text(sub:dict, status, metadata:dict):
    match status:
        case 'QUEUED':
            first_line = f"- Titulo da publicação em fila: {metadata.get('dc.title', '')}"
            report_txt = break_text(first_line)
            report_txt += [  f"      Submetido em: {adjust_datetime(sub.get('dateSubmitted', ''))}",
                            f"      Última ocorrência: {conv_stage_id_to_name(sub.get('stageId', 0))}",
                            f"      Data da última ocorrência: {adjust_datetime(sub.get('dateLastActivity', ''))}"]
        case 'SCHEDULED':
            first_line = f"- Titulo da publicação agendada: {metadata.get('dc.title', '')}"
            report_txt = break_text(first_line)
            report_txt += [  f"      Submetido em: {adjust_datetime(sub.get('dateSubmitted', ''))}",
                            f"      Última ocorrência: Agendado para publicação",
                            f"      Data da última ocorrência: {adjust_datetime(sub.get('dateLastActivity', ''))}"]
        case 'PUBLISHED':
            first_line = f"- Titulo da publicação concluída: {metadata.get('dc.title', '')}"
            report_txt = break_text(first_line)

        case 'DECLINED':
            first_line = f"- Titulo da publicação rejeitada: {metadata.get('dc.title', '')}"
            report_txt = break_text(first_line)
            report_txt += [  f"- Titulo da publicação rejeitada: {metadata.get('dc.title', '')}",
                            f"      Submetido em: {adjust_datetime(sub.get('dateSubmitted', ''))}",
                            f"      Última ocorrência: {conv_stage_id_to_name(sub.get('stageId', 0))}",
                            f"      Data da última ocorrência: {adjust_datetime(sub.get('dateLastActivity', ''))}"]
        case _: report_txt = []
    return report_txt

def check_if_has_been_uploaded(submission_id: int, files:list, last_updated:str):
    manager = SubmissionManager()
    data = manager.get_submission(submission_id)
    if data:
        filenames = data.get('Filenames', [])
        if filenames == [file['filename'] for file in files]:
            file_ids = data.get('FileIds', [])
            if file_ids == [file['fileId'] for file in files]:
                if last_updated == data.get('LastUpdated', ''):
                    return True
    return False

def register_uploaded_submission(submission_id: int, files:list, last_updated:str):
    manager = SubmissionManager()
    filenames = [file['filename'] for file in files]
    file_ids = [file['fileId'] for file in files]
    if manager.already_uploaded(submission_id):
        manager.edit_submission(submission_id, file_ids, filenames, last_updated)
    else:
        manager.add_submission(submission_id, file_ids, filenames, last_updated)

def clear_temp_files():
    for file in os.listdir(TEMP_FILES):
        delete_file(os.path.join(TEMP_FILES, file))

def maintain_only_scheduled_subs_in_registry(submission_status_dict: dict):
    manager = SubmissionManager()
    scheduled_subs = submission_status_dict.get('SCHEDULED', None)
    scheduled_subs_ids = [str(sub.get('submissionId')) for sub in scheduled_subs]
    registered_subs_ids = [sub_id for sub_id in manager.data.keys()]
    if scheduled_subs:
        for reg in registered_subs_ids:
            if reg not in scheduled_subs_ids:
                manager.remove_submission(reg)

def save_this_run(submission_status_dict: dict):
    saver = RegisterRun()
    for status, submissions in submission_status_dict.items():
        saver.edit_a_status(status, len(submissions))
    saver.set_new_date((datetime.now()- timedelta(hours=3)).strftime('%d-%m-%Y %H:%M:%S'))

def submissions_to_percentual(total_subs: int):
    """ Returns how much a submissions should add to the percentual of the progress bar """
    try:
        perc = 80 / total_subs
    except:
        perc = 1
    return perc

