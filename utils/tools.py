import os
import re

def collect_authors(authors: list):
    authors_and_contributors = {'creator': '', 'contributor': ''}
    for author in authors:
        for language, group in author.get('userGroupName', {}).items():
            match group:
                case 'Author' | 'Autor':
                    authors_and_contributors['creator'] = author.get('fullName', '')
                    for language, name in author.get('familyName', {}).items():
                        authors_and_contributors['creator'] += ' ' + name
                    for language, name in author.get('givenName', {}).items():
                        authors_and_contributors['creator'] += ', ' + name
                    authors_and_contributors['publisher'] = author.get('affiliation', {})
                case 'Editor':
                    authors_and_contributors['contributor'] = author.get('fullName', '')
                    for language, name in author.get('familyName', {}).items():
                        authors_and_contributors['contributor'] += ' ' + name
                    for language, name in author.get('givenName', {}).items():
                        authors_and_contributors['contributor'] += ', ' + name
                case 'Co-Author' | 'Co-Autor':
                    authors_and_contributors['contributor'] += author.get('fullName', '')
                    for language, name in author.get('familyName', {}).items():
                        authors_and_contributors['contributor'] += ' ' + name
                    for language, name in author.get('givenName', {}).items():
                        authors_and_contributors['contributor'] += ', ' + name
    return authors_and_contributors

def collect_publication_info(publication_data: dict):
    """Function to collect dublincore metadata from the publication dictionary

    Args:
        publication (dict): https://docs.pkp.sfu.ca/dev/api/ojs/3.4#tag/Submissions-Publications/paths/~1submissions~1%7BsubmissionId%7D~1publications/post
    """
    metadata_list = ['title', 'creator', 'subject', 'description', 'publisher', 'contributor','date',
                    'type', 'format', 'identifier', 'source', 'language', 'relation', 'coverage', 'rights']
    dublincore = {key: '' for key in metadata_list}

    dublincore['title'] = (publication_data.get('fullTitle', {})).get('pt_BR', '')

    creator_publisher_contributors = collect_authors(publication_data.get('authors', []))
    dublincore.update(creator_publisher_contributors)

    dublincore['subject'] = publication_data.get('keywords', {})

    dublincore['description'] = publication_data.get('subjects', {})

    dublincore['date'] = publication_data.get('datePublished', '')
    dublincore['type'] = publication_data.get('type', {})

    #dublincore['format'] is the MIME type of the file downloaded

    dublincore['identifier'] = publication_data.get('doiObject', '')
    dublincore['source'] = publication_data.get('source', {})
    dublincore['language'] = publication_data.get('languages', {})
    dublincore['relation'] = publication_data.get('source', {})
    dublincore['coverage'] = publication_data.get('categoryIds', [])
    dublincore['rights'] = publication_data.get('copyrightHolder', {})


    return dublincore

def build_metadata(data: dict):
    metadata = {
                "dc.title": [
                {
                    "value": data.get('title'),
                    "language": "en",
                    "authority": None,
                    "confidence": -1
                }
                ],
                "dc.subject": [
                {
                    "value": data.get('subject'),
                    "language": "en",
                    "authority": None,
                    "confidence": -1
                }
                ],
                "dc.description.abstract": [
                {
                    "value": data.get('description'),
                    "language": "en",
                    "authority": None,
                    "confidence": -1
                }
                ],
                "dc.creator": [
                {
                    "value": data.get('creator'),
                    "language": "en",
                    "authority": None,
                    "confidence": -1
                }
                ],
                "dc.publisher": [
                {
                    "value": data.get('publisher'),
                    "language": "en",
                    "authority": None,
                    "confidence": -1
                }
                ],
                "dc.contributor.author": [
                {
                    "value": data.get('contributor'),
                    "language": "pt",
                    "authority": None,
                    "confidence": -1
                }
                ],
                "dc.type": [
                {
                    "value": data.get('type'),
                    "language": "en",
                    "authority": None,
                    "confidence": -1
                }
                ],
                "dc.date.issued": [
                {
                    "value": data.get('date'),
                    "language": "en",
                    "authority": None,
                    "confidence": -1
                }
                ],
                "dc.identifier": [
                {
                    "value": data.get('identifier'),
                    "language": "en",
                    "authority": None,
                    "confidence": -1
                }
                ],
                "dc.source": [
                {
                    "value": data.get('source'),
                    "language": "en",
                    "authority": None,
                    "confidence": -1
                }
                ],
                "dc.language": [
                {
                    "value": data.get('language'),
                    "language": "en",
                    "authority": None,
                    "confidence": -1
                }
                ],
                "dc.relation": [
                {
                    "value": data.get('relation'),
                    "language": "en",
                    "authority": None,
                    "confidence": -1
                }
                ],
                "dc.coverage": [
                {
                    "value": data.get('coverage'),
                    "language": "en",
                    "authority": None,
                    "confidence": -1
                }
                ],
                "dc.rights": [
                {
                    "value": data.get('rights'),
                    "language": "en",
                    "authority": None,
                    "confidence": -1
                }
                ],
                "dc.format": [
                {
                    "value": data.get('format'),
                    "language": "en",
                    "authority": None,
                    "confidence": -1
                }
                ]
            }
    return metadata

def format_filename(text: str, lowercase: bool = True) -> str:
    text = re.sub(r'[<>:"/\\|?*]', '_', text)
    text = re.sub(r'\s+', '_', text.strip())
    text = re.sub(r'[^\x00-\x7F]', '', text)
    if lowercase:
        text = text.lower()

    return text[:200]
