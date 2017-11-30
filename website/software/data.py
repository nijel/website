from django.utils.translation import ugettext_lazy
from debrepo import debrepo_context

SCREENSHOTS = {
    'ukolovnik/ukolovnik-0.1.png': ugettext_lazy('Ukolovnik 0.1'),
    'ukolovnik/ukolovnik-0.3.png': ugettext_lazy('Ukolovnik 0.3'),
    'ukolovnik/ukolovnik-oxygen.png': ugettext_lazy('Ukolovnik 1.4 with Oxygen theme'),
    'codeconv/codeconv-wine.png': ugettext_lazy('CodeConv running in Wine'),
    'codeconv/codeconv.png': ugettext_lazy('CodeConv in Czech language'),
    'kalcatel/calendar.png': ugettext_lazy('Calendar display'),
    'kalcatel/call.png': ugettext_lazy('Call listing'),
    'kalcatel/conflict.png': ugettext_lazy('Conflict resolution'),
    'kalcatel/contact.png': ugettext_lazy('Contact display'),
    'kalcatel/info.png': ugettext_lazy('Phone information'),
    'kalcatel/main.png': ugettext_lazy('Main screen'),
    'kalcatel/message.png': ugettext_lazy('Message display'),
    'kalcatel/todo.png': ugettext_lazy('Todo display'),
    'slovnik/stardict-1.png': ugettext_lazy('StarDict showing Czech-English dictionary'),
    'gammu/gammu-screen.png': ugettext_lazy('Gammu screenshot'),
    'wammu/wammu-displaysms.png': ugettext_lazy('Wammu screenshot'),
    'phpmyadmin/main-page.png': ugettext_lazy('phpMyAdmin screenshot'),
    'weblate/main.png': ugettext_lazy('Weblate screenshot'),
    'wessie/alcatel.png': ugettext_lazy('Alcatel theme'),
    'wessie/default.png': ugettext_lazy('Default theme'),
    'wessie/languages.png': ugettext_lazy('Languages administration'),
    'wessie/plugins.png': ugettext_lazy('Plugin management'),
    'wessie/supermarket.png': ugettext_lazy('Supermarket theme'),
    'winexit/winexit.png': ugettext_lazy('Help window'),
    'debian/swirl.png': ugettext_lazy('Debian swirl'),
    'gepes/2011-10-27_10-56-18.png': ugettext_lazy('Main screen'),
    'gepes/2011-10-27_10-56-53.png': ugettext_lazy('Compass showing sun azimuth'),
    'gepes/2011-10-27_10-57-15.png': ugettext_lazy('Moon information screen'),
    'gepes/2011-10-27_10-57-29.png': ugettext_lazy('Sun information screen'),
    'gepes/2011-10-27_10-57-49.png': ugettext_lazy('Compass'),
    'gepes/2011-10-27_10-58-03.png': ugettext_lazy('GPS details screen'),
    'dofcalc/2011-10-26_10-46-40.png': ugettext_lazy('Main screen'),
    'dofcalc/2011-10-26_10-47-22.png': ugettext_lazy('Camera configuration'),
    'dofcalc/2011-10-26_10-47-46.png': ugettext_lazy('Lenses configuration'),
    'bitcoin/bitcoin.png': 'Bitcoin',
}

PROGRAMS = [
    {
        'id': 'weblate',
        'name': 'Weblate',
        'url': 'https://weblate.org/',
        'description': ugettext_lazy('Weblate is web based translation tool with tight Git integration. It features simple and clean user interface, propagation of translations across subprojects or automatic linking to source files.'),
        'links': [
            {'name': ugettext_lazy('Demo server'), 'url': 'https://demo.weblate.org/'},
            {'name': 'Github', 'url': 'https://github.com/WeblateOrg/weblate/'},
            ],
        'screenshot': 'main.png',
        'shotlink': 'https://weblate.org/',
    },
    {
        'id': 'phpmyadmin',
        'name': 'phpMyAdmin',
        'url': 'https://www.phpmyadmin.net/',
        'description': ugettext_lazy('<a href="https://www.phpmyadmin.net/">phpMyAdmin</a> is a free software tool written in PHP intended to handle the administration of MySQL over the World Wide Web. phpMyAdmin supports a wide range of operations with MySQL. The most frequently used operations are supported by the user interface (managing databases, tables, fields, relations, indexes, users, permissions, etc), while you still have the ability to directly execute any SQL statement.'),
        'links': [
            {'name': ugettext_lazy('Demo server'), 'url': 'https://demo.phpmyadmin.net/'},
            {'name': 'Wiki', 'url': 'https://wiki.phpmyadmin.net/'},
            {'name': 'Planet', 'url': 'https://planet.phpmyadmin.net/'},
            {'name': ugettext_lazy('Daily snapshots'), 'url': '/software/phpmyadmin/'},
            ],
        'screenshot': 'main-page.png',
        'shotlink': 'https://www.phpmyadmin.net/try/',
    },
    {
        'id': 'gammu',
        'name': 'Gammu',
        'url': 'https://wammu.eu/gammu/',
        'description': ugettext_lazy('Software for managing mobile phones and creating SMS gateway. Gammu is the name of the project as well as name of command line utility, which you can use to control your phone. It is written in C and built on top of libGammu.'),
        'links': [
            {'name': 'Gammu SMSD', 'url': 'https://wammu.eu/smsd/'},
            {'name': 'python-gammu', 'url': 'https://wammu.eu/python-gammu/'},
            ],
        'screenshot': 'gammu-screen.png',
        'shotlink': 'https://wammu.eu/screenshots/gammu/',
    },
    {
        'id': 'wammu',
        'name': 'Wammu',
        'url': 'https://wammu.eu/wammu/',
        'description': ugettext_lazy('<a href="https://wammu.eu/">Wammu</a> is a program to manage data in your cell phone such as contacts, calendar or messages. It is built on <a href="https://wammu.eu/libgammu/">Gammu library</a>, which provides abstraction layer to work with different cell phones from different vendors (including Nokia, Sony-Ericsson, Motorola, Samsung, Siemens, Huawei and others).'),
        'screenshot': 'wammu-displaysms.png',
        'shotlink': 'https://wammu.eu/screenshots/wammu/',
    },
    {
        'link': 'odorik',
    },
    {
        'link': 'utidylib',
    },
    {
        'link': 'debian',
    },
    {
        'link': 'bitcoin',
    },
    {
        'link': 'slovnik',
    },
    {
        'link': 'gepes',
    },
    {
        'link': 'dofcalc',
    },
    {
        'link': 'ukolovnik',
    },
    {
        'link': 'enca',
    },
    {
        'link': 'imap-utils',
    },
    {
        'link': 'photo-uploader',
    },
    {
        'link': 'codeconv',
    },
    {
        'link': 'filebrowser',
    },
    {
        'link': 'polld',
    },
    {
        'link': 'wessie',
    },
    {
        'link': 'diva',
    },
    {
        'link': 'hotsanic',
    },
    {
        'link': 'kalcatel',
    },
    {
        'link': 'alcasync',
    },
    {
        'link': 'winexit',
    },
]

PAGES = {
    'phpmyadmin': {
        'title': ugettext_lazy('phpMyAdmin daily snapshots'),
    },
    'polld': {
        'title': 'polld',
        'description': ugettext_lazy('Simple polling daemon.'),
    },
    'ukolovnik': {
        'title': ugettext_lazy('Ukolovnik todo manager'),
        'description': ugettext_lazy('Simple <a href="/software/ukolovnik/">todo application</a> using PHP and MySQL. It does not provide user authentication, only simple task sorting into categories and personal/work issues. It automatically detects links and formats text of entries.'),
        'screenshot': 'ukolovnik-oxygen.png',
    },
    'slovnik': {
        'title': ugettext_lazy('Dictionaries for StarDict'),
        'description': ugettext_lazy('As I like StarDict much, I decided to hack scripts that will convert some <a href="/software/slovnik/">useful dictionaries</a> to it\'s format.'),
        'screenshot': 'stardict-1.png',
    },
    'gepes': {
        'title': 'GePeS',
        'screenshot': '2011-10-27_10-56-53.png',
        'description': ugettext_lazy('Various GPS and compass based tools for Nokia N9 (Harmattan).'),
    },
    'dofcalc': {
        'title': 'DOF Calc',
        'screenshot': '2011-10-26_10-46-40.png',
        'description': ugettext_lazy('Simple tool in Qt Quick to calculate depth of field for photographers for Nokia N9 (Harmattan)..'),
    },
    'enca': {
        'title': 'Enca',
        'description': ugettext_lazy('Enca is an <a href="/software/enca/">Extremely Naive Charset Analyser</a>. It detects character set and encoding of text files and can also convert them to other encodings using either a built-in converter or external libraries and tools like libiconv, librecode, or cstocs.'),
    },
    'odorik': {
        'title': 'Odorik',
        'description': ugettext_lazy('Python module and command line utility to interact with <a href="https://www.odorik.cz/">Odorik</a> API.'),
    },
    'utidylib': {
        'title': 'uTidylib',
        'description': ugettext_lazy('Python module for the HTML tidy library.'),
    },
    'imap-utils': {
        'title': 'IMAP utils',
        'description': ugettext_lazy('Simple IMAP utilities written in Python.'),
    },
    'photo-uploader': {
        'title': 'Photo uploader',
        'description': ugettext_lazy('Simple application to upload photos to minilab.'),
    },
    'codeconv': {
        'title': 'CodeConv',
        'description': ugettext_lazy('Charset conversion program for Windows.'),
        'screenshot': 'codeconv.png',
    },
    'filebrowser': {
        'title': 'filebrowser',
        'description': ugettext_lazy('Tool for displaying directory listing in PHP pages.'),
    },
    'wessie': {
        'title': 'Wessie',
        'description': ugettext_lazy('Web site system written in PHP.'),
        'screenshot': 'languages.png',
    },
    'diva': {
        'title': 'Diva',
        'description': ugettext_lazy('Shell scripts for managing Diva MP3 player.'),
    },
    'hotsanic': {
        'title': ugettext_lazy('HotSaNIC modules'),
        'description': ugettext_lazy('Simple monitoring modules gor HotSaNIC'),
    },
    'kalcatel': {
        'title': 'KAlcatel',
        'description': ugettext_lazy('KAlcatel is program for KDE to manage Alcatel 50x or 70x phone (only 501 is currently tested). It is known to work on Linux, but as well it may work anywhere where KDE 3.x work.'),
        'screenshot': 'main.png',
    },
    'alcasync': {
        'title': 'AlcaSync',
        'description': ugettext_lazy('Command line utility and library to work with Alcatel phones.'),
    },
    'winexit': {
        'title': 'WinExit',
        'description': ugettext_lazy('Utility for shutting down, rebooting, hibernating and suspending computer and logging of user.'),
        'screenshot': 'winexit.png',
    },
    'debian': {
        'title': 'Debian',
        'description': ugettext_lazy('I am a Debian Developer and you can find here various packages for Debian.'),
        'context': debrepo_context,
        'screenshot': 'swirl.png',
        'shotlink': 'https://www.debian.org/',
    },
    'bitcoin': {
        'title': 'Bitcoin',
        'description': ugettext_lazy('I am running a Bitcoin node and ElectrumX server.'),
        'screenshot': 'bitcoin.png',
        'shotlink': 'https://btc.cihar.com/',
    },
    'ntp': {
        'title': 'NTP server',
        'decription': ugettext_lazy('Publicly available NTP server.'),
    },
    'jabber': {
        'title': 'Jabber server',
        'decription': ugettext_lazy('Publicly available Jabber server.'),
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
            program['url'] = '/software/%s/' % program['link']
        program['id'] = program['link']
    if 'screenshot' in program:
        program['smallshot'] = '/media/screenshots/%s/tiny/%s' % (program['id'], program['screenshot'])
        if not 'shotlink' in program:
            program['shotlink'] = '/software/%s/screenshots/' % program['id']
        if not 'shottitle' in program:
            program['shottitle'] = SCREENSHOTS['%s/%s' % (program['id'], program['screenshot'])]

