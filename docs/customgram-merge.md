# CustomGram: Wraithgram features on Jerkgram 13.2

CustomGram is Jerkgram 1.2.0 (Telegram-iOS **13.2**) with the **Wraithgram** feature system
ported on top. This file records how the port was made, so the next merge is repeatable.

## Sources

| Role | Repository | Revision |
|---|---|---|
| Target (ours) | Jerkgram 1.2.0 source snapshot | `35662291` (Telegram-iOS 13.2) |
| Merge base | upstream Telegram-iOS | `279f89e4d4f63f17227bf877dc3d8990f22ecd58` (13.1.2) |
| Features (theirs) | Wraithgram | `7ffb0fc4` |

## What was ported

- `Wraithgram/` — `WGCore`, `WGHooks`, `WGSettingsUI`, `Features` (Ghost Mode, Anti-Delete,
  Messages, Appearance, Interface, Voice, Camera Masks, Calls Media, Security, Network Spoof,
  Vless, Profile Export, Extras, RegDate, Session Backup) and `Strings`.
- Host files: a 3-way `git merge-file --diff3` of every file Wraithgram touches outside
  `Wraithgram/`. 276 files merged cleanly; **91 files (163 conflict blocks) were resolved by
  hand** with the rule "keep both sides": Jerkgram's 13.2 APIs and features stay, Wraithgram's
  hooks/`WRAITH:` blocks are layered on top, never dropping either.
- Build wiring: `Telegram/BUILD`, each host module's `BUILD`, `WGFeatures` aggregator through
  `submodules/TelegramUI/BUILD`.
- Infrastructure that phase 1 skipped: `.bazelrc` (`try-import build-system/WGXcode.bazelrc`),
  `.gitignore` (WG configs, `build-output/`), `.gitmodules` (absolute submodule URLs), and
  `.github/workflows/build.yml`.
- Two host files were deliberately **not** touched: `AccountStateManagementUtils.swift`
  (`StateReplay`) and `CoreListChatHistoryBackend.swift`.

## Known judgement calls

- The app is presented as **Wraithgram**: `Telegram/BUILD` sets `bundle_name = "Wraithgram"`,
  `CFBundleDisplayName` in the app and extension plists, and the `wraithgram://` / `wg://` URL
  schemes. The primary icon is still Jerkgram's `JerkgramGlassReveal`; Wraithgram's icon is an
  alternate icon. The visible name and the home-screen icon therefore do not match yet — the
  branding pass is still open.
  `InfoPlist.strings` branding changes from the donor were skipped on purpose.
- `ChatSearchNavigationContentNode`: Wraithgram's bookmarks row and Jerkgram's time-machine row
  are stacked; the exact spacing needs a visual check.
- `TabBarComponent`: Jerkgram's iOS 27 `isSystemLayout` keeps its 62 pt bar thickness, so
  Wraithgram's "tab bar height" offset has no effect there (icons, labels and width do follow
  the organizer style).
- `PeerInfoScreenSettingsActions`: 13.2 adds accounts directly; Wraithgram's premium account
  limit still applies app-wide through `AccountUtils`.
- `DeleteMessagesInteractively`: ids kept by Wraithgram's anti-delete hook are not reported in
  the "messages deleted" notification.
- Build scripts keep Wraithgram naming (`wraithgram-configuration*.json`,
  `Wraithgram-for-resign.ipa`); rename during the branding pass together with the config keys.

## Build reproducibility

The snapshot vendors its submodules as plain files. `.gitmodules` is kept as the upstream
reference, but there are no gitlinks: `git submodule status` is empty and `actions/checkout` has
nothing to initialise. Two host fixes that used to live in a gitignored `build-system/WGPatches/`
are part of the tree now:

- `build-system/bazel-rules/rules_apple/apple/internal/compilation_support.bzl` — the strip
  action sets `use_default_shell_env = True`, so `--action_env=DEVELOPER_DIR` written by
  `WGXcodeConfig.sh` reaches `xcrun` (macOS 27 LaunchServices reports only the newest Xcode);
- `submodules/TgVoipWebrtc/tgcalls/tgcalls/platform/darwin/VideoCameraCapturer.mm` — every
  captured frame is handed to `WGCallFrameBridge` before cropping and encoding (call masks).

`WGBuild.sh`, `WGBuildRelease.sh` and `WGBuildResign.sh` no longer look for
`build-system/WGPatches/`; a clean checkout used to fail at that step. Re-apply the two fixes
after every upstream sync: [`docs/ios/upstream-sync.md`](ios/upstream-sync.md).

`python3 build-system/WGPreflight.py` checks both fixes, the default test suite and the device
credential guard without Xcode or Bazel; `.github/workflows/checks.yml` runs it and the
build-system unit tests on every push. `.github/workflows/build.yml` runs the Wraithgram host
tests after the IPA build.

## Release status

`main` is the Jerkgram 1.2.0 source snapshot (`v1.2.0`): `JERKGRAM_RELEASE.json` and
`public-source-manifest.json` describe that tag, not this branch. The `customgram` branch is an
unreleased development branch on top of `v1.2.0`. Before distributing an IPA built from it,
create a new tag and release record and regenerate the manifest — do not present the 1.2.0 hashes
as this branch's provenance.

## Building

The build needs macOS, but not necessarily your Mac: the GitHub-hosted `xcode-27` runner image is
arm64 with Xcode 27.1 as the default (27.2 also installed) and the iOS 27.1 SDK, so
`.github/workflows/compile.yml` can verify the simulator build and the Wraithgram host tests without
secrets or device signing. The ready device workflow is **Actions → "Build IPA for re-signing"**
(`.github/workflows/build.yml`), with repository secrets `TELEGRAM_API_ID` and
`TELEGRAM_API_HASH`; a device IPA is refused without your own credentials
(`build-system/WGConfigCheck.py --device`). The artifact is `Wraithgram-for-resign.ipa` (rename
when branded). Locally use `build-system/WGBuildResign.sh` the same way; simulator builds use
`build-system/WGBuild.sh` and may keep the template public Telegram values.
