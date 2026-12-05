# Syncing Telegram-iOS into CustomGram

CustomGram is Jerkgram 1.2.0 (Telegram-iOS **13.2**) with the Wraithgram feature system on top.
The snapshot vendors its submodules as plain files, so an upstream release is not merged as a
submodule update: it is applied as a patch against the recorded base commit.

## Prerequisites

```sh
git remote add upstream https://github.com/TelegramMessenger/Telegram-iOS.git   # once
git fetch upstream master
git status --porcelain          # must be empty; build outputs and configs are gitignored
```

`build-system/upstream-base` holds the Telegram commit the tree is based on. The commit must be
present locally; a shallow clone needs `git fetch upstream <commit>` or an unshallow of the paths
used by the diff.

## Apply the release

```sh
build-system/WGUpstreamSync.sh <telegram-commit>
```

The script diffs `<base>..<commit>`, skips files CustomGram deleted, and applies the result with
`git apply -3`. It exits:

- `0` — applied cleanly; review `git diff --cached` and commit;
- `3` — applied with conflicts; every conflicted file is printed and must be resolved by hand;
- `1` — the patch did not apply and nothing changed.

The merge rule is **keep both sides**: Jerkgram's 13.2 APIs and features stay, Wraithgram's
`WRAITH:` blocks and hook calls are layered on top, neither is dropped. `docs/customgram-merge.md`
records the shape of the last port (276 clean files, 91 files / 163 conflict blocks resolved by
hand).

## Re-apply the vendored fixes

These two files are intentionally modified outside `Wraithgram/` and are not carried by the
upstream patch. A sync that replaces them silently breaks the build or call masks:

1. `build-system/bazel-rules/rules_apple/apple/internal/compilation_support.bzl` —
   `use_default_shell_env = True` on the `ObjcBinarySymbolStrip` action, so
   `--action_env=DEVELOPER_DIR` from `WGXcodeConfig.sh` reaches `xcrun`.
2. `submodules/TgVoipWebrtc/tgcalls/tgcalls/platform/darwin/VideoCameraCapturer.mm` — the
   `WGCallFrameBridge` hook in `captureOutput:didOutputSampleBuffer:fromConnection:` (call masks).

Check both after every sync:

```sh
git diff <telegram-commit> -- build-system/bazel-rules/rules_apple/apple/internal/compilation_support.bzl \
  submodules/TgVoipWebrtc/tgcalls/tgcalls/platform/darwin/VideoCameraCapturer.mm
```

If the diff no longer shows the `WRAITH:` blocks, restore them from the previous CustomGram
commit before building.

## Verify

```sh
build-system/WGBuild.sh                 # simulator build; own api_id is a warning here
build-system/WGBuildResign.sh 1         # device IPA; own api_id and bundle ID are required
```

Run the host tests that gate the feature modules:

```sh
BAZEL="$(ls -1 build-input/bazel-* | head -1)"
"$BAZEL" test //Wraithgram/WGCore:WGCoreTests //Wraithgram/WGSettingsUI:WGSettingsUIModelTests \
  //Wraithgram/Features/Shared:WGFeaturesSharedTests //Wraithgram/Features/AntiDelete:WGAntiDeleteTests \
  --test_output=errors
```

For a released branch also update the release record: new tag, `JERKGRAM_RELEASE.json`,
`public-source-manifest.json`, IPA/source SHA-256. The v1.2.0 hashes describe the tag, not a
development branch.
