# Repository Guidelines

## Project Structure

One Django project serves cihar.com and blog.cihar.com. The `config` package
provides a settings and URL profile for each site. Keep site-specific code in
`website` and `blog`, shared presentation in `common`, and blog models and
queries in `posts`. Both profiles use the same database. Preserve the `posts`
app label and migration history when moving code.

Keep migrations, tests, templates, and static assets with the Django app that
owns them. Namespace templates and static assets by app name. Keep gettext
catalogs in `locale/<language>/LC_MESSAGES/`.

Use `legacy/website/` and `legacy/blog/` as ignored local references for existing
URLs, content, templates, and assets. Commit reviewed site content and synthetic
fixtures. Keep credentials, production databases, legacy imports, backups, and
deployment-only media outside Git and the container build context.

## Local Development

Use the project's Python environment and run Django commands from the repository
root. Set `DJANGO_SETTINGS_MODULE` to `config.settings.website` or
`config.settings.blog` to select the profile.

- `python manage.py check` checks the selected profile.
- `python manage.py migrate` applies migrations to the shared local database.
- `python manage.py runserver` starts the selected development server.

Build one container image for both profiles. Run one service per site and apply
database migrations once per deployment. Supply production settings and secrets
at runtime.

## Code Style and Localization

Use four spaces for Python indentation, `snake_case` for modules and
functions, and `PascalCase` for classes. Follow standard Django patterns
and prefer type hints for new code. Run `uv run --locked prek run --all-files`
for the repository's linting and formatting checks, including Ruff.

Mark user-facing interface text with Django's `gettext()` or
`gettext_lazy()` in Python and `{% translate %}` or `{% blocktranslate %}`
in templates. Use named placeholders so translators can reorder values.
Refresh catalogs with `python manage.py makemessages -l cs` for Czech, for
example, and compile them with `python manage.py compilemessages`.

## Testing

Add focused Django tests in `tests.py` or `tests/test_*.py`, using
`test_*` method names. Cover affected URLs and rendered output, including
language selection when it changes. Run `python manage.py test` under both profiles. Cover cross-site behavior
when changing the shared post model or publication queries.

## Commits and Pull Requests

Follow the Conventional Commits style used in `chore: ignore legacy sources`.
Use a scope when it clarifies the change, for example
`fix(blog): preserve archived post URLs`. In pull requests, explain the
motivation, summarize verification, link related issues, and include
screenshots when the interface changes visibly.
