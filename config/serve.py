"""Start Granian with the selected site's public file directories."""

import os

from django.conf import settings


def main() -> None:
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.website")
    command = [
        "granian",
        "--interface",
        "wsgi",
        "--host",
        "0.0.0.0",
        "--no-ws",
        "--access-log",
        "--respawn-failed-workers",
        "--static-path-expires",
        "2592000",
        "--static-path-route",
        "/static",
        "--static-path-mount",
        str(settings.STATIC_ROOT),
    ]
    if settings.CIHAR_SITE == "blog" and settings.MEDIA_ROOT.is_dir():
        command.extend(
            [
                "--static-path-route",
                "/media",
                "--static-path-mount",
                str(settings.MEDIA_ROOT),
            ]
        )
    os.execvp(command[0], [*command, "config.wsgi:application"])


if __name__ == "__main__":
    main()
