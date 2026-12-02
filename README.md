# cihar.com and blog.cihar.com

Two site profiles share one Django project and one database. The website reads
published blog posts from the same tables the blog uses.

## Local development

Install Python 3.12, uv, and GNU gettext. From the repository root, run:

```sh
uv sync
uv run python manage.py migrate
uv run python manage.py seedsample
uv run python manage.py compilemessages
uv run python manage.py collectstatic --noinput
```

Start the profiles in separate terminals:

```sh
uv run python manage.py runserver 8000 --settings=config.settings.website
uv run python manage.py runserver 8001 --settings=config.settings.blog
```

Open [the website](http://localhost:8000/) and [the blog](http://localhost:8001/).
Both use the same local `db.sqlite3`. To link website post lists to the local
blog, set `CIHAR_BLOG_ORIGIN=http://localhost:8001` for the website.

Run tests with `uv run python manage.py test --settings=config.settings.website`
and `uv run python manage.py test --settings=config.settings.blog`.

## Runtime configuration

Select a profile with `DJANGO_SETTINGS_MODULE`. Set `DJANGO_PRODUCTION=1` and
provide `DJANGO_SECRET_KEY` at runtime. Host allowlists default to the sites'
existing hostnames and localhost. Override them with a space-separated
`DJANGO_ALLOWED_HOSTS` when needed. Set `DJANGO_TRUST_PROXY_HTTPS=1` only behind
a proxy that sets and sanitizes `X-Forwarded-Proto`. Configure additional trusted
origins with `DJANGO_CSRF_TRUSTED_ORIGINS` using space-separated HTTPS origins.

Point both services and the migration job at the same database. For SQLite set
`CIHAR_DB_NAME` to an absolute path on a writable shared volume. For PostgreSQL
set `CIHAR_DB_ENGINE=postgresql` and the applicable `CIHAR_DB_NAME`,
`CIHAR_DB_HOST`, `CIHAR_DB_PORT`, `CIHAR_DB_USER`, and `CIHAR_DB_PASSWORD`
variables. PostgreSQL requires libpq. Keep the existing Django Sites row for the
blog domain and use `DJANGO_SITE_ID` if its ID differs from 1.

Set `CIHAR_MEDIA_ROOT` to the directory holding deployment-managed public blog
media. Set `CIHAR_DOWNLOADS_ROOT` and `CIHAR_DEBIAN_ROOT` to the read-only
filesystem paths used for download sizes and Debian package listings. The site
continues to link to the public download host. Set `CIHAR_BLOG_ORIGIN` to
override the canonical blog origin. Static files are collected to
`CIHAR_STATIC_ROOT`, which defaults to `staticfiles/`.

## Licensing

See [LICENSE](LICENSE) for new project code and [the legacy notices](LEGACY-NOTICES.md)
for imported code and content.
