from debian import deb822
from django.conf import settings
import os.path


def debrepo_context(request):
    pkglist = []
    srclist = []
    try:
        for section in ["main", "contrib", "non-free"]:
            sectionlist = {}
            for arch in ["i386", "amd64"]:
                packages_path = os.path.join(
                    settings.DEBIAN_REPO_PATH,
                    "dists",
                    "sid",
                    section,
                    "binary-%s" % arch,
                    "Packages",
                )
                with open(packages_path) as handle:
                    for pkg in deb822.Packages.iter_paragraphs(handle):
                        data = {
                            "path_%s" % pkg["architecture"]: pkg["filename"],
                            "name": pkg["package"],
                            "version": pkg["version"],
                            "description": pkg["description"].split("\n")[0],
                            "long_description": pkg["description"].split("\n")[1:],
                        }
                        if pkg["package"] not in sectionlist:
                            sectionlist[pkg["package"]] = {}
                        sectionlist[pkg["package"]].update(data)
            if len(sectionlist) > 0:
                packagelist = sorted(sectionlist.values(), key=lambda x: x["name"])
                pkglist.append({"name": section, "list": packagelist})

            sources_path = os.path.join(
                settings.DEBIAN_REPO_PATH, "dists", "sid", section, "source", "Sources"
            )
            srcsection = []
            with open(sources_path) as handle:
                for pkg in deb822.Packages.iter_paragraphs(handle):
                    srcsection.append(
                        {
                            "name": pkg["package"],
                            "dsc": os.path.join(
                                pkg["directory"], pkg["files"].split("\n")[1].split()[2]
                            ),
                            "tar": os.path.join(
                                pkg["directory"], pkg["files"].split("\n")[2].split()[2]
                            ),
                            "version": pkg["version"],
                        }
                    )
                    if "vcs-browser" in pkg:
                        srcsection[-1]["vcs"] = pkg["vcs-browser"]
                    try:
                        srcsection[-1]["deb"] = os.path.join(
                            pkg["directory"], pkg["files"].split("\n")[3].split()[2]
                        )
                    except IndexError:
                        pass
            if len(srcsection) > 0:
                srclist.append({"name": section, "list": srcsection})
    except IOError:
        pass

    return {
        "pkglist": pkglist,
        "srclist": srclist,
    }
