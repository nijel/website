from django.shortcuts import render_to_response
from django.template import RequestContext
from django.http import Http404
from django.utils.translation import ugettext as _, ugettext_lazy

PROGRAMS = [
    {
        'name': 'Gammu',
        'url': 'http://wammu.eu/gammu/',
        'description': ugettext_lazy('Software for managing mobile phones and creating SMS gateway. Gammu is the name of the project as well as name of command line utility, which you can use to control your phone. It is written in C and built on top of libGammu.'),
        'links': [
            {'name': 'Gammu SMSD', 'url': 'http://wammu.eu/smsd/'},
            {'name': 'python-gammu', 'url': 'http://wammu.eu/python-gammu/'},
            ],
    },
    {
        'name': 'Wammu',
        'url': 'http://wammu.eu/wammu/',
        'description': ugettext_lazy('Wammu is a program to manage data in your cell phone such as contacts, calendar or messages. It is built on Gammu library, which provides abstraction layer to work with different cell phones from different vendors (including Nokia, Sony-Ericsson, Motorola, Samsung, Siemens, Huawei and others).'),
    },
    {
        'name': 'phpMyAdmin',
        'url': 'http://www.phpmyadmin.net/',
        'description': ugettext_lazy('phpMyAdmin is a free software tool written in PHP intended to handle the administration of MySQL over the World Wide Web. phpMyAdmin supports a wide range of operations with MySQL. The most frequently used operations are supported by the user interface (managing databases, tables, fields, relations, indexes, users, permissions, etc), while you still have the ability to directly execute any SQL statement.'),
        'links': [
            {'name': 'Demo server', 'url': 'http://demo.phpmyadmin.net/'},
            {'name': 'Wiki', 'url': 'http://wiki.phpmyadmin.net/'},
            {'name': 'Planet', 'url': 'http://planet.phpmyadmin.net/'},
            ],
    },
    {
        'name': 'Ukolovnik',
        'url': '/software/ukolovnik/',
        'description': ugettext_lazy('Simple todo application using PHP and MySQL. It does not provide user authentication, only simple task sorting into categories and personal/work issues. It automatically detects links and formats text of entries.'),
    },
    {
        'name': 'Slovnik',
        'url': '/software/slovnik/',
        'description': ugettext_lazy('As I like StarDict much, I decided to hack scripts that will convert some useful dictionaries to it\'s format.'),
    },
    {
        'name': 'Enca',
        'url': 'http://gitorious.org/enca/',
        'description': ugettext_lazy('Enca is an Extremely Naive Charset Analyser. It detects character set and encoding of text files and can also convert them to other encodings using either a built-in converter or external libraries and tools like libiconv, librecode, or cstocs.'),
    },
    {
        'name': 'IMAP utils',
        'url': '/software/imap-utils/',
        'description': ugettext_lazy('Simple IMAP utilities written in Python.'),
    },
    {
        'name': 'Photo uploader',
        'url': '/software/photo-uploader/',
        'description': ugettext_lazy('Simple application to upload photos to minilab.'),
    },
    {
        'name': 'CodeConv',
        'url': '/software/codeconv/',
        'description': ugettext_lazy('Charset conversion program for Windows.'),
    },
    {
        'name': 'filebrowser',
        'url': '/software/filebrowser/',
        'description': ugettext_lazy('Tool for displaying directory listing in PHP pages.'),
    },
    {
        'name': 'polld',
        'url': '/software/polld/',
        'description': ugettext_lazy('Simple polling daemon.'),
    },
    {
        'name': 'Wessie',
        'url': '/software/wessie/',
        'description': ugettext_lazy('Web site system written in PHP.'),
    },
    {
        'name': 'Diva',
        'url': '/software/diva/',
        'description': ugettext_lazy('Shell scripts for managing Diva MP3 player.'),
    },
    {
        'name': ugettext_lazy('HotSaNIC modules'),
        'url': '/software/hotsanic/',
        'description': ugettext_lazy('Simple monitoring modules gor HotSaNIC'),
    },
    {
        'link': 'kalcatel',
    },
    {
        'link': 'alcasync',
    },
]

PAGES = {
    'polld': {},
    'ukolovnik': {
        'title': ugettext_lazy('Ukolovnik todo manager'),
        'flattr': '56990/Ukolovnik',
    },
    'slovnik': {
        'title': ugettext_lazy('Dictionaries for StarDict'),
        'flattr': '75685/Dictionaries-for-StarDict',
    },
    'imap-utils': {
        'title': 'IMAP utils',
        'flattr': '76178/IMAP-utils',
    },
    'photo-uploader': {
        'title': 'Photo uploader',
        'flattr': '76195/Photo-uploader',
    },
    'codeconv': {
        'title': 'CodeConv',
    },
    'filebrowser': {},
    'wessie': {
        'title': 'Wessie',
    },
    'diva': {
        'title': 'Diva',
    },
    'hotsanic': {
        'title': ugettext_lazy('HotSaNIC modules'),
    },
    'kalcatel': {
        'title': 'KAlcatel',
        'description': ugettext_lazy('KAlcatel is program for KDE to manage Alcatel 50x or 70x phone (only 501 is currently tested). It is known to work on Linux, but as well it may work anywhere where KDE 3.x work.'),
    },
    'alcasync': {
        'title': 'AlcaSync',
        'description': ugettext_lazy('Command line utility and library to work with Alcatel phones.'),
    },
}

for program in PROGRAMS:
    if 'link' in program:
        page = PAGES[program['link']]
        for key in page:
            program[key] = page[key]
        if not 'name' in program:
            program['name'] = program['title']
        if not 'url' in program:
            program['url'] = '/software/%s' % program['link']


def index(request):
    return render_to_response('software/index.html', RequestContext(request, {
        'programs': PROGRAMS,
        'title': ugettext_lazy('Software'),
    }))

def page(request, software):
    try:
        page = PAGES[software]
    except KeyError:
        raise Http404('Page %s not found!' % software)

    if 'template' in page:
        template = page['template']
    else:
        template = 'software/%s.html' % software

    if 'title' in page:
        title = page['title']
    else:
        title = software

    if 'flattr' in page:
        flattr = page['flattr']
    else:
        flattr = None

    return render_to_response(template, RequestContext(request, {
        'title': title,
        'flattr': flattr,
    }))
