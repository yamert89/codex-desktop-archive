# Maintainer Runbook

## Routine Operation

The workflow is scheduled every 12 hours (`0 */12 * * *`, UTC). It can also be run manually with `workflow_dispatch`.

Expected outcomes:

- New ChatGPT Desktop Linux DEB version or artifact bytes: workflow publishes a new release.
- Same package version and artifact bytes: workflow checks that the corresponding GitHub Release exists and skips release creation without downloading existing release assets. If the release is missing, it is recreated and fully verified during publication.
- Verification failure: workflow fails and publishes nothing.

The first successful Linux DEB run creates the first `chatgpt-deb-v<version>` release and writes `manifest/latest.json`.

## Manual Run

Use GitHub Actions:

1. Open the `Capture ChatGPT Linux DEB` workflow.
2. Run `workflow_dispatch`.
3. Inspect the workflow summary.
4. If a release was created, verify the attached manifest and release notes.

## Manual Release Verification

To check the latest archived release's assets, attached manifest, release notes, and tag target, run from the repository root with GitHub CLI authentication:

```bash
python3 scripts/render_release_notes.py --manifest manifest/latest.json --output out/latest-release-notes.md
./scripts/verify_existing_release.sh manifest/latest.json out/latest-release-notes.md
```

This downloads all release assets and increases their download counters. Routine captures with unchanged artifacts do not perform this check.

## Before Publicizing The Repository

Check:

- README is current.
- `SECURITY.md` is present.
- The latest release has `chatgpt-deb-manifest.json`.
- The latest release has both amd64 and arm64 DEB assets.
- The latest release notes include hashes and limitations.
- The workflow has not used `--clobber`.

## Failure Handling

If DEB package verification fails:

- do not publish the artifact
- check whether the official source URL changed
- check whether package metadata changed intentionally
- open an issue with the captured failure details

If a tag already exists with different bytes:

- do not overwrite it
- open an issue
- compare the existing release manifest with the candidate manifest
- publish a corrected release only with explicit maintainer review

## Local Test Commands

```bash
python3 -m unittest discover -s tests -v
bash -n scripts/capture_source.sh
bash -n scripts/publish_release.sh
bash -n scripts/verify_existing_release.sh
python3 -m py_compile scripts/inspect_deb.py scripts/make_manifest.py scripts/render_release_notes.py scripts/should_release.py scripts/release_guard.py
```
