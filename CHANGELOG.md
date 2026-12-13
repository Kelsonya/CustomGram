# Changelog

All notable changes to the CustomGram branch are recorded here. The base is the Jerkgram 1.2.0
source snapshot (`v1.2.0`, Telegram-iOS 13.2); entries describe what CustomGram changes on top of it.

## v13.2-cg.1 — 2026-12-13

First CustomGram release record. The device IPA (re-sign package, build 1) was built from this
tag by the `Build IPA for re-signing` workflow (run 49123748887) and its SHA-256 is recorded in
`CUSTOMGRAM_RELEASE.json`; `status` stays `pre-release` until the IPA is published as a release asset.

### Added

- The **Wraithgram feature system** ported onto Jerkgram 13.2: Ghost Mode, Anti-Delete
  (edit history + local archive in Time Machine), Messages, Appearance, Interface, Voice,
  Camera Masks, Calls Media (call recording), Security, Network Spoof, Vless, Profile
  Export, Extras, RegDate, Session Backup, with `ru`/`en`/`uk`/`ar` string catalogs.
- The **CustomGram build pipeline**: `WGBuild.sh` (simulator), `WGBuildResign.sh` and
  `WGBuildRelease.sh` (device IPAs), staged-IPA validation (`CustomGramIPA.py`),
  `WGPreflight.py`, `WGConfigCheck.py` device-credential guard, and `WGSimProfiles.py`
  for simulator signing.
- **GitHub Actions**: `compile.yml` (simulator compile check + Wraithgram host tests),
  `build.yml` (device IPA for re-signing, refuses Telegram's own api credentials),
  `checks.yml` (preflight + build-system unit tests on every push).
- Vendored build fixes in-tree (rules_apple strip action env, tgcalls frame bridge for
  call masks) — a clean checkout builds without gitignored patches.
- Docs: `README` (EN/RU), `docs/BUILDING.md`, `docs/customgram-merge.md` (port notes),
  `docs/ios/upstream-sync.md`, `SECURITY.md`, `SUPPORT.md`, `THIRD_PARTY_NOTICES.md`.

### Changed

- Branding: CustomGram name, monogram icon and settings footer credit (Kelsonya);
  `customgram://` URL scheme alongside the inherited ones; upstream activity telemetry
  and channel feeds removed.
- Settings unified and organized by topic; the formatting toolbar scrolls; browser
  choices simplified; ghost controls pinned.
- `CLAUDE.md` now points at the CustomGram build system first; the upstream
  gitlab-fastlanematch commands are kept as reference only.

### Fixed

- Initial-port build failures: executable bits, an orphaned asset-catalog PDF, a missing
  `LottieSettings` dependency, host Postbox imports in the guard.
- Stale `AllowedPostboxAccess.txt` entry for `GhostBaseSettingsController` that failed
  the CI compile check after the ghost-controls pin.
- Bazel prefetch retries in the compile workflow.

### Removed

- Upstream leftovers: `Random.txt`, `.gitlab-ci.yml`, the orphaned Jerkgram readme
  SVGs under `assets/`; the merged `backup/customgram-brand` branch and the phantom
  `cg` remote.
- The upstream telemetry and release-channel wiring (see Changed).

### Known issues

- Visual judgement-calls from the port still need a device pass: the bookmarks row
  spacing next to the time-machine row, the tab bar height under iOS 27 `isSystemLayout`,
  and the formatting toolbar scroll feel (`docs/customgram-merge.md`).
