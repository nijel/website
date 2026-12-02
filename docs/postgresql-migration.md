# Migrate the production sites from MariaDB to PostgreSQL

Keep the legacy MariaDB deployment authoritative until both new services and
their infrastructure are ready. Rehearse on private databases while the legacy
site continues serving traffic. The importer sanitizes the snapshot on the way
into PostgreSQL. There is no prerequisite data migration on MariaDB.

## Prepare the image and databases

- Select a [published image by digest](../README.md#containers-and-deployment).
  Provision a UTF-8 PostgreSQL 17 database, both application services, and a
  private route that can serve the production hostnames for smoke tests.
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

## Prepare public media and downloads

- Copy the public trees from `/home/nijel/blog-images/` and
  `/home/nijel/blog-downloads/` on the legacy host. Preserve the directory
  structure, filenames, and case. Make both trees readable by Nginx. If Nginx
  runs in a container, mount the trees read-only into that container. Add these
  locations to the `blog.cihar.com` server block alongside the application
  proxy, using the paths visible to Nginx. Use the same locations during
  rehearsal.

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

- Copy `/srv/http/cihar.com/abc-blog/` from the legacy host, preserving relative
  paths and case. Make it readable by Nginx and mount it read-only if Nginx runs
  in a container. Add this location to the server blocks serving `cihar.com`
  and `cs.cihar.com`, using the path visible to Nginx.

  ```nginx
  location /abc-blog/ {
      alias /srv/http/cihar.com/abc-blog/;
      autoindex off;
  }
  ```

- The image already contains the checked-in `/media/` assets, including the
  site's screenshots and the blog's local Open Graph images. Copy any
  additional public files served under `/media/` on the live blog, keeping
  their paths relative to `/media/`. Mount the copy read-only in the blog
  service and point `CIHAR_MEDIA_ROOT` at its in-container path.
- Mount the existing download and Debian trees read-only in the website service
  and set `CIHAR_DOWNLOADS_ROOT` and `CIHAR_DEBIAN_ROOT` to their in-container
  paths. The app uses them to show sizes and package listings. Keep
  `dl.cihar.com` and `debian.cihar.com` serving the download URLs.
- At cutover, send the legacy website URLs to Django by removing their old
  Nginx rewrite rules from the new website server blocks. The website app
  owns those redirects, including `/gammu/phonedb/history.png`. Both apps serve
  the bundled `/favicon.ico` and `/robots.txt` with 30-day caching.
- Route the legacy Enca and Photo Uploader documentation URLs to Django and
  remove their old Nginx file aliases. The image includes the signed GPG
  migration statement and the public GPG and SSH keys at their original root
  URLs. Route those files to Django as well.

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
- Run the [smoke-test links](#smoke-test-links) through the private route using
  the production hostnames.
- Sign in to the [blog admin](https://blog.cihar.com/admin/) with the existing
  account. On the rehearsal database, create a new record and check that its ID
  follows the imported sequence.
  Rehearse the traffic switch and the rollback with the team operating the
  infrastructure. Resolve unexpected data or URL differences before cutover.

### Smoke-test links

- Open the [English website](https://cihar.com/),
  [Czech website](https://cs.cihar.com/), and [blog](https://blog.cihar.com/).
  Check Czech navigation and compare the recent posts and software-page post
  lists with the imported data. Check download sizes on
  [DOF Calc](https://cihar.com/software/dofcalc/) and package listings and
  nonzero download sizes on the [Debian page](https://cihar.com/software/debian/).
- Open [Spring cleanup](https://blog.cihar.com/archives/2019/05/29/spring-cleanup/)
  and its [legacy URL](https://blog.cihar.com/2019/05/29/spring-cleanup/index.php).
  Confirm that the legacy URL lands on the canonical post. Compare the
  [FOSDEM post's comments](https://blog.cihar.com/archives/2017/01/30/see-you-fosdem/)
  with the fixture to check public and moderated comment visibility. Check the
  [RSS feed](https://blog.cihar.com/rss.xml), [Atom feed](https://blog.cihar.com/atom.xml),
  and [sitemap](https://blog.cihar.com/sitemap.xml).
- Open the [archived JPEG](https://blog.cihar.com/images/blog/2019/cleanup.jpg),
  [archived SVG](https://blog.cihar.com/images/blog/2017/weblate-future.svg), and
  [bundled Open Graph image](https://blog.cihar.com/media/og/bitcoin.png).
  Compare the [Gammu source archive](https://blog.cihar.com/downloads/2007-01/gammu-cmake.tar.bz2)
  with the original. Check 30-day caching on the Nginx archive responses and
  check for HTTP 206 when requesting a download range.

  ```sh
  curl --silent --show-error --range 0-15 --dump-header - --output /dev/null \
      https://blog.cihar.com/downloads/2007-01/gammu-cmake.tar.bz2
  ```

- Open the ABC Blog [archived page](https://cihar.com/abc-blog/kul/default.asp.html)
  and [PNG](https://cihar.com/abc-blog/stardict-1.png) on the English site and
  the [same page](https://cs.cihar.com/abc-blog/kul/default.asp.html) and
  [PNG](https://cs.cihar.com/abc-blog/stardict-1.png) on the Czech site. Compare
  them with the originals and expect HTTP 403 at the archive root on the
  [English site](https://cihar.com/abc-blog/) and [Czech site](https://cs.cihar.com/abc-blog/).
- Compare the [signed GPG statement](https://cihar.com/gpg-migration-2009.txt),
  [GPG public keys](https://cihar.com/michal-cihar.gpg),
  [Ed25519 public key](https://cihar.com/michal-cihar.id_ed25519.pub), and
  [RSA public key](https://cihar.com/michal-cihar.id_rsa.pub) with the originals.
- Check the old [Gammu image URL](https://cihar.com/gammu/phonedb/history.png),
  [Enca API page](https://cihar.com/software/enca/doc/libenca-Analyser.html),
  and [Photo Uploader manual](https://cihar.com/software/photo-uploader/doc/).
  Expect permanent redirects to `https://wammu.eu/phones/history.png`,
  `https://ossrevival.org/enca/libenca-Analyser.html`, and
  `/software/photo-uploader/`, respectively. Verify that the old index links
  for [English](https://cihar.com/index.html) and [Czech](https://cs.cihar.com/index.html)
  redirect to the homepage on the same hostname. The
  [duplicate publications path](https://cihar.com/publications/publications/debian/01-uvod.html)
  should redirect to `/publications/debian/01-uvod.html`.

## Cut over and retain rollback

1. Once the new infrastructure is ready, pause writes on the legacy site,
   including admin actions and background jobs. Export a fresh JSON fixture
   while writes are paused.
2. Migrate and import into a fresh production PostgreSQL target using the
   rehearsed image digest and source timezone. Repeat the data verification and
   read-only smoke tests through the private route.
3. Switch both sites together and keep writes paused while you repeat the
   [smoke-test links](#smoke-test-links) over the public route. If a check fails,
   route both sites back to MariaDB and resume legacy writes. If the checks
   pass, enable writes on PostgreSQL and retain
   the legacy deployment and final export for the rollback window. Reconcile
   any PostgreSQL-only writes before rolling back after writes have resumed.
