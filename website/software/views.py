from django.shortcuts import render_to_response
from django.template import RequestContext

PROGRAMS = [
    {
        'name': 'Gammu',
        'url': 'http://wammu.eu/gammu/',
        'description': 'Software for managing mobile phones and creating SMS gateway.',
        'links': [
            {'name': 'Gammu SMSD', 'url': 'http://wammu.eu/smsd/'},
            {'name': 'python-gammu', 'url': 'http://wammu.eu/python-gammu/'},
            ],
    },
    {
        'name': 'Wammu',
        'url': 'http://wammu.eu/wammu/',
        'description': 'GUI program for managing mobile phones written in Python.',
    },
    {
        'name': 'phpMyAdmin',
        'url': 'http://www.phpmyadmin.net/',
        'description': 'Most popular MySQL frontend implemented in PHP.',
        'links': [
            {'name': 'Demo server', 'url': 'http://demo.phpmyadmin.net/'},
            {'name': 'Wiki', 'url': 'http://wiki.phpmyadmin.net/'},
            {'name': 'Planet', 'url': 'http://planet.phpmyadmin.net/'},
            ],
    },
    {
        'name': 'Ukolovnik',
        'url': '/software/ukolovnik/',
        'description': 'Simple todo manager written in PHP.',
    },
    {
        'name': 'Slovnik',
        'url': '/software/slovnik/',
        'description': 'Dictionaries for StarDict and conversion scripts.',
    },
    {
        'name': 'IMAP utils',
        'url': '/software/imap-utils/',
        'description': 'Simple IMAP utilities written in Python.',
    },
    {
        'name': 'Photo uploader',
        'url': '/software/photo-uploader/',
        'description': 'Simple application to upload photos to minilab.',
    },
    {
        'name': 'CodeConv',
        'url': '/software/codeconv/',
        'description': 'Charset conversion program for Windows.',
    },
    {
        'name': 'filebrowser',
        'url': '/software/filebrowser/',
        'description': 'Tool for displaying directory listing in PHP pages.',
    },
    {
        'name': 'polld',
        'url': '/software/polld/',
        'description': 'Simple polling daemon.',
    },
    {
        'name': 'Wessie',
        'url': '/software/wessie/',
        'description': 'Web site system written in PHP.',
    },
]

def index(request):
    return render_to_response('software/index.html', RequestContext(request, {
        'programs': PROGRAMS,
        'title': 'Software',
    }))
