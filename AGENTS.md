# Repository Guidelines

## Project Structure

This repository will host the localized Django app for cihar.com and
blog.cihar.com. The root currently contains `README.md`, `LICENSE`, and
`.gitignore`. Use `legacy/website/` and `legacy/blog/`, when available, as
local references for existing URLs, content, templates, and assets. Keep
those checkouts outside version control for this repository.

As you add the Django scaffold, group code by Django app and keep migrations,
tests, templates, and static assets with the app that owns them. Namespace
templates and static assets by app name. Keep gettext catalogs in
`locale/<language>/LC_MESSAGES/`.

## Local Development

The root checkout has no build or test configuration yet. Once `manage.py`
and the development dependencies are in place, run these from the repository root
using the project's Python environment.

- `python manage.py check` checks Django configuration.
- `python manage.py migrate` applies migrations to the local database.
- `python manage.py runserver` starts the development server.

## Code Style and Localization

Use four spaces for Python indentation, `snake_case` for modules and
functions, and `PascalCase` for classes. Follow standard Django patterns
and prefer type hints for new code. Use the repository's Ruff rules once
configured.

Mark user-facing interface text with Django's `gettext()` or
`gettext_lazy()` in Python and `{% translate %}` or `{% blocktranslate %}`
in templates. Use named placeholders so translators can reorder values.
Refresh catalogs with `python manage.py makemessages -l cs` for Czech, for
example, and compile them with `python manage.py compilemessages`.

## Testing

Add focused Django tests in `tests.py` or `tests/test_*.py`, using
`test_*` method names. Cover affected URLs and rendered output, including
language selection when it changes. Run `python manage.py test` once the
scaffold is available. The repository has no coverage threshold yet.

## Commits and Pull Requests

Follow the Conventional Commits style used in `chore: ignore legacy sources`.
Use a scope when it clarifies the change, for example
`fix(blog): preserve archived post URLs`. In pull requests, explain the
motivation, summarize verification, link related issues, and include
screenshots when the interface changes visibly.
