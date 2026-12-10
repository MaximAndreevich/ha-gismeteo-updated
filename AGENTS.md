# Working on Gismeteo

This repository contains the `gismeteo` custom Home Assistant integration in
`custom_components/gismeteo`. It is a fork: existing upstream links and
maintainer metadata do not necessarily describe the fork's ownership.

## Local skills

Read the relevant skill before doing the corresponding work:

- [Home Assistant integration](skills/home-assistant-integration/SKILL.md):
  integration code, config flows, entities, translations and tests.
- [HACS release](skills/ha-hacs-release/SKILL.md): release preparation,
  versioning, packaging and HACS validation.

## Development

- Read `ai_knowlegde_base.md` before starting work and update it after
  significant project changes, including structure or major logic changes.
- Inspect the existing implementation and relevant tests before changing behavior.
- Preserve existing entity and configuration identifiers unless a migration is
  part of the task. Respect the declared minimum Home Assistant version in
  `hacs.json`; do not assume a newer API is available at that minimum.
- Use `pytest` or a targeted test under `tests/` to validate behavior changes.
  `tests/README.md` describes setup. CI also runs Ruff, flake8 and pylint.
- `scripts/lint` modifies files; use `ruff check .` and `ruff format . --check`
  for read-only checks. Report checks that could not run.
- Do not run `scripts/release` casually: it commits, tags and modifies version
  files. Inspect the release workflow and script before any release task.
