---
name: home-assistant-integration
description: Develop, debug, review, or maintain this Home Assistant custom integration, including config flows, entities, data fetching, translations, and tests.
---

# Home Assistant integration

Project-specific guidance informed by the [home-assistant-integration candidate](https://github.com/denysdovhan/home-assistant-developer/blob/main/skills/home-assistant-integration/SKILL.md).

1. Read `AGENTS.md` and inspect the affected files in `custom_components/gismeteo`
   and their tests. The integration uses a separate API client, cache, config
   flow, weather platform and sensor platform; follow existing boundaries.
2. For Home Assistant APIs relevant to the change, check the current
   [developer documentation](https://developers.home-assistant.io/) and the
   version supported by this repository. Consider compatibility before adopting
   newer patterns. Do not assume existing code meets current quality rules.
3. Keep network and disk I/O out of entity properties. Handle setup, updates,
   failures and unloading using patterns appropriate to the supported HA version.
   Avoid exposing credentials or personal location data in logs or diagnostics.
4. Preserve existing entity IDs, unique IDs and config entries unless an explicit
   migration is designed. Update translations and user-facing documentation when
   changes affect them.
5. Add or adjust tests for changed behavior, including relevant error cases; run
   focused tests and appropriate lint checks. Report any unverified compatibility
   or checks that could not be run.
