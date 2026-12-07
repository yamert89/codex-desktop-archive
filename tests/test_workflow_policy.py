import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CAPTURE_WORKFLOW = ROOT / ".github" / "workflows" / "capture.yml"
PUBLISH_SCRIPT = ROOT / "scripts" / "publish_release.sh"


class WorkflowPolicyTests(unittest.TestCase):
    def test_skip_path_does_not_download_existing_release_assets(self):
        workflow = CAPTURE_WORKFLOW.read_text(encoding="utf-8")
        verify_section = workflow.split("  verify-release:", 1)[1].split("  publish:", 1)[0]

        self.assertIn("Report unchanged capture", workflow)
        self.assertIn("if: steps.effective_decision.outputs.should_release != 'true'", workflow)
        self.assertIn("Existing release assets were not downloaded.", workflow)
        self.assertNotIn("verify_existing_release.sh", verify_section)
        self.assertNotIn("gh release download", verify_section)

    def test_unchanged_manifest_without_release_still_publishes(self):
        workflow = CAPTURE_WORKFLOW.read_text(encoding="utf-8")

        self.assertIn("Check whether unchanged release exists", workflow)
        self.assertIn("gh release view \"${{ steps.decision.outputs.tag }}\"", workflow)
        self.assertIn("release asset missing for unchanged manifest", workflow)
        self.assertIn("if: steps.effective_decision.outputs.should_release == 'true'", workflow)

    def test_verify_release_checkout_does_not_persist_credentials(self):
        workflow = CAPTURE_WORKFLOW.read_text(encoding="utf-8")
        verify_section = workflow.split("  verify-release:", 1)[1].split("  publish:", 1)[0]

        self.assertNotIn("fetch-depth: 0", verify_section)
        self.assertIn("persist-credentials: false", verify_section)
        self.assertNotIn("persist-credentials: true", verify_section)

    def test_workflow_runs_on_ubuntu(self):
        workflow = CAPTURE_WORKFLOW.read_text(encoding="utf-8")

        self.assertIn("runs-on: ubuntu-latest", workflow)
        self.assertNotIn("runs-on: macos-latest", workflow)

    def test_publish_job_reinspects_deb_artifacts(self):
        workflow = CAPTURE_WORKFLOW.read_text(encoding="utf-8")

        publish_section = workflow.split("  publish:", 1)[1]
        self.assertIn("python3 scripts/inspect_deb.py \"$amd64_asset\" out/final-publish-deb-amd64-inspection.json --architecture amd64", publish_section)
        self.assertIn("python3 scripts/inspect_deb.py \"$arm64_asset\" out/final-publish-deb-arm64-inspection.json --architecture arm64", publish_section)
        self.assertIn("python3 scripts/release_guard.py verify-local-artifact", publish_section)

    def test_workflow_uses_linux_deb_source_and_artifact_names(self):
        workflow = CAPTURE_WORKFLOW.read_text(encoding="utf-8")

        self.assertIn("DEB_AMD64_URL: https://persistent.oaistatic.com/codex-app-prod/linux/deb/latest/chatgpt_amd64.deb", workflow)
        self.assertIn("DEB_ARM64_URL: https://persistent.oaistatic.com/codex-app-prod/linux/deb/latest/chatgpt_arm64.deb", workflow)
        self.assertIn("artifacts/chatgpt_amd64.deb", workflow)
        self.assertIn("artifacts/chatgpt_arm64.deb", workflow)
        self.assertIn("ChatGPT-Desktop-${version}-linux-amd64.deb", workflow)
        self.assertIn("ChatGPT-Desktop-${version}-linux-arm64.deb", workflow)
        self.assertNotIn("ChatGPT-Desktop-${version}-macos.dmg", workflow)

    def test_publish_script_creates_git_tag_before_draft_release(self):
        script = PUBLISH_SCRIPT.read_text(encoding="utf-8")

        self.assertIn("ensure_release_tag \"$tag\" \"$target_sha\"", script)
        self.assertLess(
            script.index("ensure_release_tag \"$tag\" \"$target_sha\""),
            script.index("gh release create \"$tag\""),
        )
        self.assertNotIn("--target \"$target_sha\"", script)


if __name__ == "__main__":
    unittest.main()
