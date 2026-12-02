# Migrate the production sites from MariaDB to PostgreSQL

Keep the legacy MariaDB deployment authoritative until both new services and
their infrastructure are ready. Rehearse on private databases while the legacy
site continues serving traffic. The importer sanitizes the snapshot on the way
into PostgreSQL. There is no prerequisite data migration on MariaDB.

## Prepare the image and databases

- Select a [published image by digest](../README.md#containers-and-deployment).
  Provision a UTF-8 PostgreSQL 17 database, both application services, and a
  private route that can serve the production hostnames for smoke tests.
  Configure the existing media and download mounts.
- Configure the migration job and both application services with
  `CIHAR_DB_ENGINE=postgresql` and the applicable `CIHAR_DB_NAME`,
  `CIHAR_DB_HOST`, `CIHAR_DB_PORT`, `CIHAR_DB_USER`, and `CIHAR_DB_PASSWORD`.
  Use the same database for all three. Set `DJANGO_SITE_ID=1` for the blog.
  Supply the [production runtime settings](../README.md#runtime-configuration)
  to the application services.
- On the Docker host, set `DEPLOY_IMAGE` to the full image reference by digest,
  `DOCKER_NETWORK` to the network that can reach PostgreSQL, and
  `TARGET_ENV_FILE` to a protected file with the runtime environment from
  the preceding step. The migration and import run as one-off containers
  from that same image.

## Export and import

1. Copy [the export script](../scripts/export_legacy_blog.py) to the legacy
   host. Use the existing production Django environment and settings. Set
   `EXPORT_SCRIPT` to the copied script and `FIXTURE` to a new file in
   a protected directory. From the legacy checkout, run:

   ```sh
   umask 077
   python manage.py shell --verbosity 0 < "$EXPORT_SCRIPT" > "$FIXTURE"
   ```

   The script runs Django's JSON `dumpdata` in a read-only MariaDB snapshot
   transaction and preserves datetime microseconds. The importer also accepts
   plain JSON from `dumpdata --all` for the same models, provided the export
   includes `contenttypes.contenttype` and uses numeric IDs. Stock Django JSON
   rounds datetime precision down to milliseconds. Transfer the fixture to
   the Docker host through a protected channel and keep it outside the build
   context. It contains account and commenter data.

   Record the export time, source record counts, and latest publication date.
   The reviewed SQL snapshot had 1,549 posts, 39 tags, 3,906 tag links,
   1,283 comments, 239 comment flags, 2,113 admin log entries, three Sites
   rows, and one user. Its newest post was from May 2019. Use the actual
   counts from each new export for verification.
2. Run the schema migration once on the Docker host.

   ```sh
   docker run --rm --network "$DOCKER_NETWORK" --env-file "$TARGET_ENV_FILE" \
       "$DEPLOY_IMAGE" python manage.py migrate --noinput --settings=config.settings.blog
   ```

3. Stream the fixture into the same image. The importer honors any
   timezone offsets already in the JSON. For timestamps without an offset,
   rehearse with `Europe/Prague` and compare near-midnight archive URLs
   and displayed times with the live site. Use `--source-time-zone UTC` if
   that comparison confirms UTC for the offset-free values. Resolve any
   ambiguous daylight-saving timestamps before import. Run the committing
   command after the dry run reports the expected counts.

   ```sh
   docker run --rm -i --network "$DOCKER_NETWORK" --env-file "$TARGET_ENV_FILE" \
       "$DEPLOY_IMAGE" python manage.py import_legacy_blog - \
       --settings=config.settings.blog --source-time-zone Europe/Prague --dry-run < "$FIXTURE"
   docker run --rm -i --network "$DOCKER_NETWORK" --env-file "$TARGET_ENV_FILE" \
       "$DEPLOY_IMAGE" python manage.py import_legacy_blog - \
       --settings=config.settings.blog --source-time-zone Europe/Prague < "$FIXTURE"
   ```

   The dry run checks the load and rolls back all rows and sequence changes.
   The committing run requires a freshly migrated target. The importer retains
   IDs, text including line endings, timestamps, comments, moderation flags,
   admin history, users, groups, and Sites. It rebuilds content-type references
   using Django's app and model names, keeps Django-generated permissions, and
   starts with fresh sessions. Sequences restart above the largest imported ID.
   The importer stops for unexpected legacy permission or
   group grants. The reviewed snapshot required clearing 459 invalid comment
   IPs and clearing the content type on 31 admin log entries for retired models.
   Keep the source fixture for those original values.

## Verify the rehearsal

- Compare target counts with the fixture and investigate differences in the
  import report. Check IDs and relationships for posts, comments, tag links,
  and moderation flags. Compare sample raw and rendered posts and comment text.
- Open both sites with their production hostnames through the private route.
  Verify recent posts, software-page post lists, canonical and legacy archive
  URLs, feeds, sitemaps, and public media. Verify that public comments are
  visible and moderated comments stay hidden.
- Test admin login with the existing account. On the rehearsal database,
  create a new record and check that its ID follows the imported sequence.
  Rehearse the traffic switch and the rollback with the team operating the
  infrastructure. Resolve unexpected data or URL differences before cutover.

## Cut over and retain rollback

1. Once the new infrastructure is ready, pause writes on the legacy site,
   including admin actions and background jobs. Export a fresh JSON fixture
   while writes are paused.
2. Migrate and import into a fresh production PostgreSQL target using the
   rehearsed image digest and source timezone. Repeat the data verification and
   read-only smoke tests through the private route.
3. Switch both sites together and keep writes paused through post-switch
   verification. If a check fails, route both sites back to MariaDB and resume
   legacy writes. If the checks pass, enable writes on PostgreSQL and retain
   the legacy deployment and final export for the rollback window. Reconcile
   any PostgreSQL-only writes before rolling back after writes have resumed.
