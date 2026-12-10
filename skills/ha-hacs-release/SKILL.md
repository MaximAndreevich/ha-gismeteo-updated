---
name: ha-hacs-release
description: Prepare or review a HACS release of this Home Assistant integration, including version metadata, validation, packaging, and release notes.
---

# HACS distribution and releases

Use for HACS readiness, release preparation, or review. This project-specific
workflow is informed by the [ha-hacs-release candidate](https://github.com/nolte/claude-home-assistant/blob/develop/skills/ha-hacs-release/SKILL.md).
Check current [HACS publishing](https://hacs.xyz/docs/publish/start/),
[integration](https://hacs.xyz/docs/publish/integration/), and, when applicable,
[default listing](https://hacs.xyz/docs/publish/include/) requirements. Do not
assume the candidate's external specifications or workflows exist here.

## Inspect and choose scope

1. Establish whether the task concerns a custom repository, a default HACS
   listing, release preparation, or publication. Check the actual fork, branch,
   working tree, tags and existing release setup. Preserve user changes.
2. Inspect `hacs.json`, `custom_components/gismeteo/manifest.json`, `const.py`,
   `requirements.txt`, `scripts/update_manifest`, `scripts/release`, and the
   HACS, hassfest, test and release workflows. Verify ownership, documentation
   and issue links; inherited upstream metadata may be wrong for the fork.
3. Keep the existing distribution model unless the task calls for changing it.
   Assess minimum Home Assistant and HACS versions from evidence and supported
   dependencies, not assumptions. Check whether hiding the default branch fits
   the available releases.

## Packaging and versions

- Check the root `hacs.json`, integration directory and manifest against current
  HACS and Home Assistant documentation. Required runtime files belong in
  `custom_components/gismeteo/`.
- If `zip_release` is enabled, configure `filename` and verify the matching
  asset exists in the release and contains the installable integration files
  in the expected layout. Attaching a ZIP alone does not enable ZIP downloads.
- HACS uses the release tag for the remote version when GitHub releases are in
  use. Verify the tag, published release, manifest version and component version
  describe the same release; account for a possible `v` prefix and prereleases.
  Do not impose a new tag scheme without checking existing automation.
- Here `scripts/update_manifest` derives the manifest version from `const.py`
  and the HACS minimum from `requirements.txt`. Check both inputs and outputs.
  `scripts/release` creates a commit and a tag without a `v` prefix, then edits
  version files again. Verify the workflow's tag filter, version parsing and
  release notes behavior against the actual tag before relying on automation.

## Validate and report

1. Run relevant tests and non-mutating lint checks. Check HACS and hassfest
   workflow results, the target release's contents and the package layout where
   available. Do not claim CI or installation passed without evidence.
2. For default listing, separately verify current HACS listing requirements,
   including brands, passing validation and a published release. Do not apply
   listing-only requirements blindly to custom-repository installation.
3. Prepare release notes covering user-visible changes, breaking changes,
   compatibility and upgrade steps. Report findings, changed paths, checks
   passed, missing evidence and remaining blockers.

Creating commits or tags, pushing, and publishing a release have external or
lasting effects. Perform them only when authorized by the requested task; inspect
the exact commands and their effects first. Release preparation alone does not
authorize publication.
