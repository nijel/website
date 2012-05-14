from django.utils.translation import ugettext as _, ugettext_lazy
from django.utils.safestring import mark_safe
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
}

PROGRAMS = [
    {
        'id': 'gammu',
        'name': 'Gammu',
        'url': 'http://wammu.eu/gammu/',
        'description': ugettext_lazy('Software for managing mobile phones and creating SMS gateway. Gammu is the name of the project as well as name of command line utility, which you can use to control your phone. It is written in C and built on top of libGammu.'),
        'links': [
            {'name': 'Gammu SMSD', 'url': 'http://wammu.eu/smsd/'},
            {'name': 'python-gammu', 'url': 'http://wammu.eu/python-gammu/'},
            ],
        'flattr': '56984/Gammu',
        'screenshot': 'gammu-screen.png',
        'shotlink': 'http://wammu.eu/screenshots/gammu/',
    },
    {
        'id': 'wammu',
        'name': 'Wammu',
        'url': 'http://wammu.eu/wammu/',
        'description': mark_safe(ugettext_lazy('<a href="http://wammu.eu/">Wammu</a> is a program to manage data in your cell phone such as contacts, calendar or messages. It is built on <a href="http://wammu.eu/libgammu/">Gammu library</a>, which provides abstraction layer to work with different cell phones from different vendors (including Nokia, Sony-Ericsson, Motorola, Samsung, Siemens, Huawei and others).')),
        'flattr': '56970/Wammu',
        'screenshot': 'wammu-displaysms.png',
        'shotlink': 'http://wammu.eu/screenshots/wammu/',
    },
    {
        'id': 'phpmyadmin',
        'name': 'phpMyAdmin',
        'url': 'http://www.phpmyadmin.net/',
        'description': mark_safe(ugettext_lazy('<a href="http://www.phpmyadmin.net/">phpMyAdmin</a> is a free software tool written in PHP intended to handle the administration of MySQL over the World Wide Web. phpMyAdmin supports a wide range of operations with MySQL. The most frequently used operations are supported by the user interface (managing databases, tables, fields, relations, indexes, users, permissions, etc), while you still have the ability to directly execute any SQL statement.')),
        'links': [
            {'name': ugettext_lazy('Demo server'), 'url': 'http://demo.phpmyadmin.net/'},
            {'name': 'Wiki', 'url': 'http://wiki.phpmyadmin.net/'},
            {'name': 'Planet', 'url': 'http://planet.phpmyadmin.net/'},
            {'name': ugettext_lazy('Daily snapshots'), 'url': '/software/phpmyadmin/'},
            ],
        'flattr': '56976/phpMyAdmin',
        'screenshot': 'main-page.png',
        'shotlink': 'http://www.phpmyadmin.net/home_page/try.php',
    },
    {
        'id': 'weblate',
        'name': 'Weblate',
        'url': 'http://weblate.org/',
        'description': mark_safe(ugettext_lazy('Weblate is web based translation tool with tight Git integration. It features simple and clean user interface, propagation of translations across subprojects or automatic linking to source files.')),
        'links': [
            {'name': ugettext_lazy('Demo server'), 'url': 'http://demo.weblate.org/'},
            {'name': 'Github', 'url': 'http://github.com/nijel/weblate/'},
            ],
        'flattr': '571085/Weblate',
        'screenshot': 'main.png',
        'shotlink': 'http://weblate.org/',
    },
    {
        'link': 'debian',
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
        'flattr': '80799/phpMyAdmin-daily-snapshots',
    },
    'polld': {
        'title': 'polld',
        'description': ugettext_lazy('Simple polling daemon.'),
    },
    'ukolovnik': {
        'title': ugettext_lazy('Ukolovnik todo manager'),
        'flattr': '56990/Ukolovnik',
        'description': mark_safe(ugettext_lazy('Simple <a href="/software/ukolovnik/">todo application</a> using PHP and MySQL. It does not provide user authentication, only simple task sorting into categories and personal/work issues. It automatically detects links and formats text of entries.')),
        'screenshot': 'ukolovnik-oxygen.png',
    },
    'slovnik': {
        'title': ugettext_lazy('Dictionaries for StarDict'),
        'flattr': '75685/Dictionaries-for-StarDict',
        'description': mark_safe(ugettext_lazy('As I like StarDict much, I decided to hack scripts that will convert some <a href="/software/slovnik/">useful dictionaries</a> to it\'s format.')),
        'screenshot': 'stardict-1.png',
    },
    'gepes': {
        'title': 'GePeS',
        'screenshot': '2011-10-27_10-56-53.png',
        'description': mark_safe(ugettext_lazy('Various GPS and compass based tools for Nokia N9 (Harmattan).')),
        'flattr': '422721/GePeS',
    },
    'dofcalc': {
        'title': 'DOF Calc',
        'screenshot': '2011-10-26_10-46-40.png',
        'description': mark_safe(ugettext_lazy('Simple tool in Qt Quick to calculate depth of field for photographers for Nokia N9 (Harmattan)..')),
        'flattr': '422718/DOF-Calc',
    },
    'enca': {
        'title': 'Enca',
        'flattr': '56995/Enca-text-encoding-detection',
        'description': mark_safe(ugettext_lazy('Enca is an <a href="/software/enca/">Extremely Naive Charset Analyser</a>. It detects character set and encoding of text files and can also convert them to other encodings using either a built-in converter or external libraries and tools like libiconv, librecode, or cstocs.')),
    },
    'imap-utils': {
        'title': 'IMAP utils',
        'flattr': '76178/IMAP-utils',
        'description': ugettext_lazy('Simple IMAP utilities written in Python.'),
    },
    'photo-uploader': {
        'title': 'Photo uploader',
        'flattr': '76195/Photo-uploader',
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
        'shotlink': 'http://www.debian.org/',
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

