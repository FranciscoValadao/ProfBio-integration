import os
import re
import mimetypes
from loguru import logger
import os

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

def collect_publication_info(publication_data: dict, files):
    """Function to collect dublincore metadata from the publication dictionary

    Args:
        publication (dict): https://docs.pkp.sfu.ca/dev/api/ojs/3.4#tag/Submissions-Publications/paths/~1submissions~1%7BsubmissionId%7D~1publications/post
    """
    # metadata_list = ['title', 'creator', 'subject', 'description', 'publisher', 'contributor','date',
    #                 'type', 'format', 'identifier', 'source', 'language', 'relation', 'coverage', 'rights']

    dublincore = {}

    dublincore['dc.title'] = (publication_data.get('fullTitle', {})).get('pt_BR', '')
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
            logger.info(f"File '{filepath}' deleted.")
        else:
            logger.warning(f"File '{filepath}' not found.")
    except Exception as e:
        logger.error(f"Error while deleting file: {e}")
