import unittest
from datetime import datetime
from email.message import Message
from unittest.mock import Mock, call
from urllib.error import HTTPError

from release import (
    MANIFEST_TYPES,
    Manifest,
    Registry,
    ReleasePlan,
    existing_plan_artifact,
    has_successful_publish,
    next_version,
    prepare,
    publish_release,
)

REPO = "/repos/nijel/website"
SOURCE = "a" * 40
MANIFEST = Manifest(b'{"schemaVersion":2}', MANIFEST_TYPES[0])
DIGEST = MANIFEST.digest
PLAN = ReleasePlan("2026.12.3", SOURCE, DIGEST)
IMAGE = f"ghcr.io/nijel/website@{DIGEST}"
PUBLISH_CHECK = {
    "conclusion": "success",
    "app": {"slug": "github-actions"},
    "details_url": "https://github.com/nijel/website/actions/runs/23/job/45",
}
CI_RUN = {
    "path": ".github/workflows/ci.yml",
    "head_sha": SOURCE,
    "head_branch": "main",
    "event": "push",
    "conclusion": "success",
}


class PrepareTests(unittest.TestCase):
    def setUp(self):
        self.github = Mock()
        self.registry = Mock()

    def test_first_release_and_month_rollover(self):
        tags = ["2026.11.99", "2026.12.01", "2026.12.2-dev", "latest"]
        self.assertEqual(next_version(tags, datetime(2026, 12, 1)), "2026.12.0")
        self.assertEqual(next_version(tags, datetime(2027, 1, 1)), "2027.1.0")

    def test_prepare_uses_trigger_month_and_existing_git_and_image_tags(self):
        self.github.get.side_effect = [
            CI_RUN,
            {"created_at": "2026-12-31T23:59:59Z"},
        ]
        self.github.pages.side_effect = [
            [{"check_runs": [PUBLISH_CHECK]}],
            [
                [{"ref": "refs/tags/v2026.12.2"}],
                [{"ref": "refs/tags/v2026.12.10"}],
            ],
        ]
        self.registry.manifest.return_value = MANIFEST
        self.registry.tags.return_value = ["2026.12.12", "sha-example", "latest"]

        plan = prepare(self.github, self.registry, REPO, "20", SOURCE)

        self.assertEqual(plan, ReleasePlan("2026.12.13", SOURCE, DIGEST))
        self.assertEqual(
            self.github.get.call_args_list[0],
            call(f"{REPO}/actions/runs/23"),
        )
        self.assertEqual(
            self.github.pages.call_args_list[0],
            call(
                f"{REPO}/commits/{SOURCE}/check-runs?check_name=publish&status=completed"
            ),
        )
        self.registry.manifest.assert_called_once_with(f"sha-{SOURCE}")

    def test_missing_successful_ci(self):
        self.github.pages.return_value = [{"check_runs": []}]
        with self.assertRaisesRegex(ValueError, "Wait for CI"):
            prepare(self.github, self.registry, REPO, "20", SOURCE)
        self.registry.manifest.assert_not_called()

    def test_missing_tested_image(self):
        self.github.pages.return_value = [{"check_runs": [PUBLISH_CHECK]}]
        self.github.get.return_value = CI_RUN
        self.registry.manifest.return_value = None
        with self.assertRaisesRegex(ValueError, "missing from GHCR"):
            prepare(self.github, self.registry, REPO, "20", SOURCE)

    def test_only_successful_ci_for_the_exact_main_push_is_eligible(self):
        self.github.pages.return_value = [{"check_runs": [PUBLISH_CHECK]}]
        for override in (
            {"path": ".github/workflows/release.yml"},
            {"head_sha": "b" * 40},
            {"head_branch": "feature"},
            {"event": "pull_request"},
            {"conclusion": "failure"},
        ):
            with self.subTest(override=override):
                self.github.get.return_value = {**CI_RUN, **override}
                self.assertFalse(has_successful_publish(self.github, REPO, SOURCE))

    def test_reuses_prior_run_plan(self):
        self.github.get.return_value = {"artifacts": [{"id": 12, "expired": False}]}
        self.assertEqual(existing_plan_artifact(self.github, REPO, "20"), "12")
        self.github.get.assert_called_once_with(
            f"{REPO}/actions/runs/20/artifacts?name=release-plan"
        )


class RegistryTests(unittest.TestCase):
    def setUp(self):
        self.api = Mock()
        self.registry = Registry("nijel/website", self.api)
        self.headers = Message()
        self.headers["Content-Type"] = MANIFEST.content_type
        self.headers["Docker-Content-Digest"] = DIGEST

    def test_promotes_original_manifest_and_reads_back_digest(self):
        path = "/v2/nijel/website/manifests/2026.12.3"
        self.api.request.side_effect = [
            HTTPError(path, 404, "Not Found", None, None),
            (b"", {}),
            (MANIFEST.body, self.headers),
        ]
        self.registry.promote(PLAN.version, MANIFEST)
        self.assertEqual(
            self.api.request.call_args_list,
            [
                call(path),
                call(
                    path,
                    method="PUT",
                    data=MANIFEST.body,
                    content_type=MANIFEST.content_type,
                ),
                call(path),
            ],
        )

    def test_rejects_mismatched_response_digest(self):
        self.api.request.return_value = (b"different manifest", self.headers)
        with self.assertRaisesRegex(ValueError, "invalid manifest"):
            self.registry.manifest(PLAN.version)

    def test_never_overwrites_a_version_tag(self):
        self.api.request.return_value = (MANIFEST.body, self.headers)
        with self.assertRaisesRegex(ValueError, "already points to"):
            self.registry.promote(
                PLAN.version, Manifest(b"different", MANIFEST.content_type)
            )
        self.api.request.assert_called_once_with(
            f"/v2/nijel/website/manifests/{PLAN.version}"
        )


class PublishTests(unittest.TestCase):
    def setUp(self):
        self.github = Mock()
        self.github.pages.return_value = []
        self.registry = Mock(image="ghcr.io/nijel/website")
        self.registry.manifest.return_value = MANIFEST
        self.release = {
            "tag_name": PLAN.git_tag,
            "html_url": f"https://github.com/nijel/website/releases/tag/{PLAN.git_tag}",
            "body": f"Container: `{IMAGE}`",
            "draft": False,
            "prerelease": False,
        }
        self.tag = {
            "tag": PLAN.git_tag,
            "object": {"type": "commit", "sha": SOURCE},
            "message": f"Release {PLAN.git_tag}\n\nImage: {IMAGE}",
        }
        self.existing_ref = {"object": {"type": "tag", "sha": "annotated-tag-sha"}}

    def test_image_failure_creates_no_git_tag_or_release(self):
        self.github.get.return_value = None
        self.registry.promote.side_effect = ValueError("GHCR rejected the manifest")
        with self.assertRaisesRegex(ValueError, "GHCR rejected"):
            publish_release(self.github, self.registry, REPO, PLAN)
        self.github.post.assert_not_called()

    def test_publishes_version_before_git_and_latest_after_release(self):
        requests = Mock()
        requests.attach_mock(self.github.post, "post")
        requests.attach_mock(self.registry.promote, "promote")
        self.github.get.return_value = None
        self.github.post.side_effect = [{"sha": "annotated-tag-sha"}, {}, self.release]

        publish_release(self.github, self.registry, REPO, PLAN)

        self.assertEqual(
            [(request[0], request.args[0]) for request in requests.mock_calls],
            [
                ("promote", PLAN.version),
                ("post", f"{REPO}/git/tags"),
                ("post", f"{REPO}/git/refs"),
                ("post", f"{REPO}/releases"),
                ("promote", "latest"),
            ],
        )
        self.assertEqual(self.github.post.call_args_list[0].kwargs["object"], SOURCE)
        self.assertEqual(
            self.github.post.call_args_list[1].kwargs["sha"], "annotated-tag-sha"
        )
        self.assertIn(IMAGE, self.github.post.call_args_list[2].kwargs["body"])

    def test_retry_after_release_finishes_latest(self):
        self.github.get.side_effect = [self.existing_ref, self.tag, self.release]
        self.github.pages.return_value = [[self.release]]
        publish_release(self.github, self.registry, REPO, PLAN)
        self.github.post.assert_not_called()
        self.assertEqual(
            self.registry.promote.call_args_list,
            [call(PLAN.version, MANIFEST), call("latest", MANIFEST)],
        )

    def test_retry_after_git_tag_creation(self):
        self.github.get.side_effect = [self.existing_ref, self.tag, None]
        self.github.post.return_value = self.release
        self.assertEqual(
            publish_release(self.github, self.registry, REPO, PLAN),
            (self.release["html_url"], True),
        )
        self.github.post.assert_called_once()
        self.assertEqual(self.github.post.call_args.args, (f"{REPO}/releases",))
        self.assertEqual(self.github.post.call_args.kwargs["make_latest"], "true")
        self.assertEqual(
            self.registry.promote.call_args_list,
            [call(PLAN.version, MANIFEST), call("latest", MANIFEST)],
        )

    def test_retry_after_release_does_not_move_latest_backward(self):
        self.github.get.side_effect = [self.existing_ref, self.tag, self.release]
        self.github.pages.return_value = [[{**self.release, "tag_name": "v2026.12.10"}]]
        self.assertEqual(
            publish_release(self.github, self.registry, REPO, PLAN),
            (self.release["html_url"], False),
        )
        self.github.post.assert_not_called()
        self.registry.promote.assert_called_once_with(PLAN.version, MANIFEST)

    def test_conflicting_git_tag_blocks_promotion(self):
        self.github.get.side_effect = [
            self.existing_ref,
            {**self.tag, "object": {"type": "commit", "sha": "b" * 40}},
        ]
        with self.assertRaisesRegex(ValueError, "different release metadata"):
            publish_release(self.github, self.registry, REPO, PLAN)
        self.registry.promote.assert_not_called()
