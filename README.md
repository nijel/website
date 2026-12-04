# cihar.com and blog.cihar.com

Two site profiles share one Django project and one database. The website reads
published blog posts from the same tables the blog uses.

## Local development

Install uv and GNU gettext. `uv sync` uses the Python version in
`.python-version` and installs it if needed. From the repository root, run:

```sh
uv sync --locked
uv run --locked python manage.py migrate
uv run --locked python manage.py seedsample
uv run --locked python manage.py compilemessages
uv run --locked python manage.py collectstatic --noinput
```

Start the profiles in separate terminals:

```sh
uv run --locked python manage.py runserver 8000 --settings=config.settings.website
uv run --locked python manage.py runserver 8001 --settings=config.settings.blog
```

Open [the website](http://localhost:8000/) and [the blog](http://localhost:8001/).
Both use the same local `db.sqlite3`. To link website post lists to the local
blog, set `CIHAR_BLOG_ORIGIN=http://localhost:8001` for the website.

Rerun `uv run --locked python manage.py collectstatic --noinput` after changing
static assets to regenerate the content-hashed URLs, then restart any running
development servers to load the updated manifest.

Install the Git pre-commit hook once per clone. Run prek manually to check all
tracked files.

```sh
uv run --locked prek install
uv run --locked prek run --all-files
```

Run tests with `uv run --locked python manage.py test --settings=config.settings.website`
and `uv run --locked python manage.py test --settings=config.settings.blog`.

## Runtime configuration

Select a profile with `DJANGO_SETTINGS_MODULE`. Set `DJANGO_PRODUCTION=1` and
provide `DJANGO_SECRET_KEY` at runtime. Host allowlists default to the sites'
existing hostnames and localhost. Override them with a space-separated
`DJANGO_ALLOWED_HOSTS` when needed. If a reverse proxy terminates HTTPS, have it
overwrite `X-Forwarded-Proto` and set `DJANGO_TRUST_PROXY_HTTPS=1` on both site
services. Configure additional trusted origins with `DJANGO_CSRF_TRUSTED_ORIGINS`
using space-separated HTTPS origins.

The container serves both Django profiles with Granian in WSGI mode. Each site
container defaults to one worker with four request threads. Set
`GRANIAN_WORKERS` or `GRANIAN_BLOCKING_THREADS` to adjust concurrency. Allow for
the database connections that those threads can open across both services.

Point both services and the migration job at the same database. SQLite is the
local default. Set `CIHAR_DB_NAME` to override its database path. Production
requires `CIHAR_DB_ENGINE=postgresql` and `CIHAR_DB_NAME`. Set the applicable
`CIHAR_DB_HOST`, `CIHAR_DB_PORT`, `CIHAR_DB_USER`, and `CIHAR_DB_PASSWORD`
variables. The Psycopg binary wheel bundles the PostgreSQL client libraries.
Keep the existing Django Sites row for the blog domain and use `DJANGO_SITE_ID`
if its ID differs from 1.

Granian serves the collected `CIHAR_STATIC_ROOT` at `/static/` on both sites.
Bundled assets, including screenshots and bundled Open Graph images, use
content-hashed URLs under that prefix. The default root is `staticfiles/`.
If you override it at runtime, supply the matching collected files and
manifest from the deployed image.

The blog also serves `/media/` from `CIHAR_MEDIA_ROOT` when that directory
exists at startup. Mount a directory containing only public files read-only
in the blog service and preserve paths relative to `/media/`. Granian sends
`Cache-Control: max-age=2592000` for both prefixes. Replacing a media file at
the same URL can leave the old copy cached for up to 30 days.

Set `CIHAR_DOWNLOADS_ROOT` to a read-only mount for download sizes. The
download links point to `dl.cihar.com`. Set `CIHAR_BLOG_ORIGIN` to
override the canonical blog origin.

## Licensing

All first-party project code, including code inherited from the legacy website
and blog, is licensed under [AGPL-3.0-only](LICENSE).

First-party site content is licensed under [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/)
unless otherwise stated. Third-party components and content retain their own
license terms. The [legacy notices](LEGACY-NOTICES.md) record the historical
engine license.

## Containers and deployment

Run `docker compose build migrate` and then `docker compose up` for the two local services and a one-time
migration and sample-data job. Both services use the image built by Compose and
share the same named database volume.

To run the same services with PostgreSQL locally, use the PostgreSQL overlay.

```sh
docker compose -f compose.yml -f compose.postgresql.yml build migrate
docker compose -f compose.yml -f compose.postgresql.yml up --no-build
```

On each successful push to `main`, GitHub Actions publishes the image that
passed the container smoke tests to `ghcr.io/nijel/website:sha-<full-commit-sha>`.
The publish job uses the `ghcr-publish` GitHub environment, whose deployment
branch policy allows only `main`. Set the package visibility to public before
relying on anonymous pulls.

The **Release** workflow runs Sundays at 10:00 UTC. To release on demand, wait
for **Test and publish** to succeed on `main`, then open **Actions → Release →
Run workflow** and select `main`. Both triggers promote the tested image for
their exact commit, even if an earlier release used the same commit.

GitHub releases use `vYEAR.MONTH.RELEASE`. The unpadded UTC month starts at 1
and its release counter starts at 0. GHCR uses the same version without the
`v` prefix. The workflow updates `latest` after publishing the GitHub release.
If a run fails, rerun it in Actions to complete the same release. If the SHA
image is still being published, wait for that CI run before retrying.

To deploy, use the digest-qualified image reference in the GitHub release.
To deploy a specific tested `main` commit, pull its SHA tag instead, replacing
`FULL_COMMIT_SHA` with the commit's full SHA.

```sh
docker pull ghcr.io/nijel/website:sha-FULL_COMMIT_SHA
```

Use the release digest or the digest printed by the pull command in the image reference
`ghcr.io/nijel/website@sha256:<digest>`. Back up the shared database, run
`python manage.py migrate --noinput` once from that image, and deploy the same
digest to both services.

Before deploying the `posts.0012_blogentry_rendered_body` migration, check
that existing posts use only the `markdown` and `html` values in
`posts_blogentry.body_markup_type`. Resolve any other values before rollout.
The migration preserves all stored post source and rendered HTML.

Before applying `posts.0011_drop_legacy_comment_tables` to an existing database,
verify that `posts.0010_archive_blog_comments` has run and compare the public,
non-removed legacy comments for the configured blog Site with the archive by
comment ID, post, author fields, text, and timestamp. Take a protected database
backup before running the cleanup migration, which permanently drops the
legacy comments and flags tables. After deployment, check a published
comment's anchor and confirm that `POST /comments/post/` returns 404.

The application runs as UID 10001. Give that user the required access to
mounted directories.
Configure the reverse proxy to route the two hostnames and any website aliases
to their corresponding services. Django handles the legacy website redirects
and both sites' bundled `/favicon.ico` and `/robots.txt`.

Keep the Granian port private to the proxy. In the blog Nginx server block,
add this location before any competing regex locations so requests for hidden
media files return 404. Let the normal proxy location handle other media paths.

```nginx
location ~ ^/media/(?:[^/]+/)*[.] {
    return 404;
}
```

Verify a known public `/media/` URL returns 200 with
`Cache-Control: max-age=2592000` and a request for a synthetic hidden file
in that mount returns 404 through Nginx.

### Public archives

Keep the archive directory structure, filenames, and case. Make the archives
readable by Nginx and mount them read-only if Nginx runs in a container. Use
paths visible to Nginx in the aliases below.

Add these locations to the `blog.cihar.com` server block.

```nginx
location /images/blog/ {
    alias /home/nijel/blog-images/;
    expires 30d;
}

location /downloads/ {
    alias /home/nijel/blog-downloads/;
    expires 30d;
}
```

Add this location to the server blocks for `cihar.com` and `cs.cihar.com`.

```nginx
location /abc-blog/ {
    alias /srv/http/cihar.com/abc-blog/;
    autoindex off;
}
```

### Monitoring

Monitor `https://cihar.com/healthz` and `https://blog.cihar.com/healthz` for an
HTTP 200 response with the plain-text body `ok` followed by a newline. This
checks that Django can serve requests. Database availability can be monitored
separately.

Docker probes the same endpoint at `http://127.0.0.1:8000/healthz` inside each
site container. If you override `DJANGO_ALLOWED_HOSTS`, include `127.0.0.1` for
the container probe.
