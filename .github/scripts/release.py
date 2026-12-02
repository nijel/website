"""Promote a tested GHCR image and publish its GitHub release."""

import base64
import hashlib
import json
import os
import re
import sys
from collections.abc import Iterable
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urljoin, urlsplit
from urllib.request import Request, urlopen

PLAN_ARTIFACT = "release-plan"
CALVER = re.compile(r"(\d{4})\.([1-9]|1[0-2])\.(0|[1-9]\d*)")
SHA = re.compile(r"[0-9a-f]{40}")
DIGEST = re.compile(r"sha256:[0-9a-f]{64}")
MANIFEST_TYPES = (
    "application/vnd.oci.image.manifest.v1+json",
    "application/vnd.oci.image.index.v1+json",
    "application/vnd.docker.distribution.manifest.v2+json",
    "application/vnd.docker.distribution.manifest.list.v2+json",
)


def version_parts(version: str) -> tuple[int, ...]:
    match = CALVER.fullmatch(version)
    return tuple(map(int, match.groups())) if match else ()


def next_version(tags: Iterable[str], now: datetime) -> str:
    period = (now.year, now.month)
    highest = max(
        (parts[2] for tag in tags if (parts := version_parts(tag))[:2] == period),
        default=-1,
    )
    return f"{now.year}.{now.month}.{highest + 1}"


@dataclass(frozen=True)
class ReleasePlan:
    version: str
    source_sha: str
    digest: str

    def __post_init__(self):
        if not (
            CALVER.fullmatch(self.version)
            and SHA.fullmatch(self.source_sha)
            and DIGEST.fullmatch(self.digest)
        ):
            raise ValueError("Invalid release plan version, source SHA, or digest")

    @property
    def git_tag(self) -> str:
        return f"v{self.version}"


class API:
    def __init__(self, origin: str, authorization: str, accept: str):
        self.origin = origin
        self.authorization = authorization
        self.accept = accept

    def request(
        self,
        path: str,
        *,
        method: str = "GET",
        data: bytes | None = None,
        content_type: str | None = None,
    ):
        url = urljoin(self.origin, path)
        if urlsplit(url).netloc != urlsplit(self.origin).netloc or not url.startswith(
            "https://"
        ):
            raise ValueError("Unexpected API URL")
        request = Request(
            url, method=method, data=data, headers={"Accept": self.accept}
        )
        request.add_unredirected_header("Authorization", self.authorization)
        if content_type:
            request.add_header("Content-Type", content_type)
        with urlopen(request, timeout=30) as response:
            return response.read(), response.headers

    def get(self, path: str, *, missing_ok: bool = False):
        try:
            body, _ = self.request(path)
        except HTTPError as error:
            if missing_ok and error.code == 404:
                return None
            raise
        return json.loads(body)

    def post(self, path: str, **fields):
        body, _ = self.request(
            path,
            method="POST",
            data=json.dumps(fields).encode(),
            content_type="application/json",
        )
        return json.loads(body)

    def pages(self, path: str):
        while path:
            body, headers = self.request(path)
            yield json.loads(body)
            next_link = re.search(r'<([^>]+)>;\s*rel="next"', headers.get("Link", ""))
            path = (
                urljoin(urljoin(self.origin, path), next_link[1]) if next_link else ""
            )


@dataclass(frozen=True)
class Manifest:
    body: bytes
    content_type: str

    @property
    def digest(self) -> str:
        return f"sha256:{hashlib.sha256(self.body).hexdigest()}"


class Registry:
    def __init__(self, repository: str, api: API):
        self.repository = repository.lower()
        self.image = f"ghcr.io/{self.repository}"
        self.api = api

    @classmethod
    def connect(cls, repository: str, *, write: bool):
        credentials = f"{os.environ['GITHUB_ACTOR']}:{os.environ['GH_TOKEN']}"
        authorization = f"Basic {base64.b64encode(credentials.encode()).decode()}"
        access = "pull,push" if write else "pull"
        query = urlencode(
            {"service": "ghcr.io", "scope": f"repository:{repository.lower()}:{access}"}
        )
        token = API("https://ghcr.io", authorization, "application/json").get(
            f"/token?{query}"
        )["token"]
        return cls(
            repository,
            API("https://ghcr.io", f"Bearer {token}", ", ".join(MANIFEST_TYPES)),
        )

    def tags(self):
        for page in self.api.pages(f"/v2/{self.repository}/tags/list?n=100"):
            yield from page["tags"] or []

    def manifest(self, reference: str) -> Manifest | None:
        try:
            body, headers = self.api.request(
                f"/v2/{self.repository}/manifests/{reference}"
            )
        except HTTPError as error:
            if error.code == 404:
                return None
            raise
        manifest = Manifest(body, headers.get_content_type())
        if (
            manifest.content_type not in MANIFEST_TYPES
            or manifest.digest != headers.get("Docker-Content-Digest")
        ):
            raise ValueError(f"GHCR returned an invalid manifest for {reference}")
        return manifest

    def promote(self, tag: str, manifest: Manifest):
        existing = self.manifest(tag)
        if existing and existing.digest == manifest.digest:
            return
        if existing and tag != "latest":
            raise ValueError(f"GHCR tag {tag} already points to {existing.digest}")
        self.api.request(
            f"/v2/{self.repository}/manifests/{tag}",
            method="PUT",
            data=manifest.body,
            content_type=manifest.content_type,
        )
        published = self.manifest(tag)
        if not published or published.digest != manifest.digest:
            raise ValueError(f"GHCR tag {tag} does not resolve to {manifest.digest}")


def existing_plan_artifact(github: API, repo: str, run_id: str) -> str:
    artifacts = github.get(
        f"{repo}/actions/runs/{run_id}/artifacts?name={PLAN_ARTIFACT}"
    )["artifacts"]
    if not artifacts:
        return ""
    if len(artifacts) != 1 or artifacts[0]["expired"]:
        raise ValueError("Expected one available release plan artifact for this run")
    return str(artifacts[0]["id"])


def has_successful_publish(github: API, repo: str, source_sha: str) -> bool:
    checks = github.pages(
        f"{repo}/commits/{source_sha}/check-runs?check_name=publish&status=completed"
    )
    repository = re.escape(repo.removeprefix("/repos"))
    run_url = re.compile(
        rf"https://github\.com{repository}/actions/runs/(\d+)/job/\d+", re.IGNORECASE
    )
    for page in checks:
        for check in page["check_runs"]:
            if (
                check["conclusion"] != "success"
                or (check["app"] or {}).get("slug") != "github-actions"
            ):
                continue
            match = run_url.fullmatch(check["details_url"] or "")
            if not match:
                continue
            run = github.get(f"{repo}/actions/runs/{match[1]}")
            if (
                run["path"] == ".github/workflows/ci.yml"
                and run["head_sha"] == source_sha
                and run["head_branch"] == "main"
                and run["event"] == "push"
                and run["conclusion"] == "success"
            ):
                return True
    return False


def prepare(
    github: API, registry: Registry, repo: str, run_id: str, source_sha: str
) -> ReleasePlan:
    if not SHA.fullmatch(source_sha):
        raise ValueError("Invalid release source commit")
    if not has_successful_publish(github, repo, source_sha):
        raise ValueError(f"Wait for CI to publish the tested image for {source_sha}")
    manifest = registry.manifest(f"sha-{source_sha}")
    if not manifest:
        raise ValueError(f"The tested SHA image for {source_sha} is missing from GHCR")
    run = github.get(f"{repo}/actions/runs/{run_id}")
    now = datetime.fromisoformat(run["created_at"])
    git_versions = (
        ref["ref"].removeprefix("refs/tags/v")
        for page in github.pages(
            f"{repo}/git/matching-refs/tags/v{now.year}.{now.month}."
        )
        for ref in page
    )
    return ReleasePlan(
        next_version([*git_versions, *registry.tags()], now),
        source_sha,
        manifest.digest,
    )


def publish_release(github: API, registry: Registry, repo: str, plan: ReleasePlan):
    manifest = registry.manifest(plan.digest)
    if not manifest or manifest.digest != plan.digest:
        raise ValueError(f"The planned GHCR image {plan.digest} is unavailable")

    ref = f"tags/{plan.git_tag}"
    image = f"{registry.image}@{plan.digest}"
    tag_message = f"Release {plan.git_tag}\n\nImage: {image}"
    existing_tag = github.get(f"{repo}/git/ref/{ref}", missing_ok=True)
    if existing_tag:
        target = existing_tag["object"]
        if target["type"] != "tag":
            raise ValueError(f"{plan.git_tag} already exists as a lightweight tag")
        tag = github.get(f"{repo}/git/tags/{target['sha']}")
        if (
            tag["tag"] != plan.git_tag
            or tag["object"]["type"] != "commit"
            or tag["object"]["sha"] != plan.source_sha
            or tag["message"].rstrip() != tag_message
        ):
            raise ValueError(
                f"{plan.git_tag} already exists with different release metadata"
            )

    registry.promote(plan.version, manifest)
    if not existing_tag:
        tag = github.post(
            f"{repo}/git/tags",
            tag=plan.git_tag,
            message=tag_message,
            object=plan.source_sha,
            type="commit",
            tagger={
                "name": "github-actions[bot]",
                "email": "41898282+github-actions[bot]@users.noreply.github.com",
            },
        )
        github.post(f"{repo}/git/refs", ref=f"refs/{ref}", sha=tag["sha"])

    version = version_parts(plan.version)
    is_latest = not any(
        release["tag_name"].startswith("v")
        and version_parts(release["tag_name"][1:]) > version
        for page in github.pages(f"{repo}/releases?per_page=100")
        for release in page
        if not release["draft"] and not release["prerelease"]
    )
    release = github.get(f"{repo}/releases/tags/{plan.git_tag}", missing_ok=True)
    if release:
        if (
            release["draft"]
            or release["prerelease"]
            or image not in (release["body"] or "")
        ):
            raise ValueError(
                f"The GitHub release for {plan.git_tag} has different release metadata"
            )
    else:
        release = github.post(
            f"{repo}/releases",
            tag_name=plan.git_tag,
            name=plan.git_tag,
            body=f"Source commit: `{plan.source_sha}`\n\nContainer: `{image}`",
            generate_release_notes=True,
            make_latest="true" if is_latest else "false",
        )
    if is_latest:
        registry.promote("latest", manifest)
    return release["html_url"], is_latest


def main(command: str, plan_path: str = ""):
    repository = os.environ["GITHUB_REPOSITORY"]
    token = os.environ["GH_TOKEN"]
    github = API(
        "https://api.github.com", f"Bearer {token}", "application/vnd.github+json"
    )
    repo = f"/repos/{repository}"
    run_id = os.environ["GITHUB_RUN_ID"]
    if command == "find-plan":
        print(f"artifact_id={existing_plan_artifact(github, repo, run_id)}")
        return

    source_sha = os.environ["GITHUB_SHA"]
    path = Path(plan_path)
    if command == "prepare":
        plan = prepare(
            github, Registry.connect(repository, write=False), repo, run_id, source_sha
        )
        path.write_text(json.dumps(asdict(plan)), encoding="utf-8")
        print(f"Selected {plan.git_tag} for {plan.source_sha} ({plan.digest})")
    elif command == "publish":
        plan = ReleasePlan(**json.loads(path.read_text(encoding="utf-8")))
        if plan.source_sha != source_sha:
            raise ValueError("The release plan targets a different commit")
        registry = Registry.connect(repository, write=True)
        release_url, is_latest = publish_release(github, registry, repo, plan)
        with Path(os.environ["GITHUB_STEP_SUMMARY"]).open(
            "a", encoding="utf-8"
        ) as summary:
            print(f"## [{plan.git_tag}]({release_url})\n", file=summary)
            print(f"- Source commit: `{plan.source_sha}`", file=summary)
            print(f"- Versioned image: `{registry.image}:{plan.version}`", file=summary)
            print(f"- Image digest: `{registry.image}@{plan.digest}`", file=summary)
            if is_latest:
                print(f"- Latest image: `{registry.image}:latest`", file=summary)
    else:
        raise ValueError(f"Unknown release command: {command}")


if __name__ == "__main__":
    try:
        main(*sys.argv[1:])
    except HTTPError as error:
        sys.exit(f"{error.url}: {error}")
    except (ValueError, URLError) as error:
        sys.exit(str(error))
