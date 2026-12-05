#!/usr/bin/env python3
"""Cheap checks that the vendored Wraithgram wiring is present.

Run:

    python3 build-system/WGPreflight.py

The snapshot vendors its submodules as plain files, so the two host fixes that used to be
gitignored patches live in the tree. A port or an upstream sync that drops them breaks the build
(missing WGPatches) or call masks (no tgcalls frame hook), and neither shows up until a full
macOS build. This script is the fast gate; it needs no Xcode, Bazel or network.

Exit status: 0 = all checks passed, 1 = at least one is missing.
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ERRORS = []


def read(relative):
    path = ROOT / relative
    try:
        return path.read_text(encoding="utf-8")
    except OSError as error:
        ERRORS.append("{}: cannot read: {}".format(relative, error))
        return ""


def check(condition, message):
    if not condition:
        ERRORS.append(message)


def main():
    # 1. Build scripts must not call apply_patch unless the patch directory exists.
    patches = ROOT / "build-system" / "WGPatches"
    for name in ("WGBuild.sh", "WGBuildRelease.sh", "WGBuildResign.sh"):
        text = read("build-system/" + name)
        check(
            "apply_patch " not in text or patches.is_dir(),
            "build-system/{}: calls apply_patch but build-system/WGPatches/ is missing".format(name),
        )

    # 2. rules_apple: the strip action must inherit --action_env (DEVELOPER_DIR).
    rules_apple = "build-system/bazel-rules/rules_apple/apple/internal/compilation_support.bzl"
    check(
        "use_default_shell_env = True" in read(rules_apple),
        "{}: the ObjcBinarySymbolStrip action lost use_default_shell_env".format(rules_apple),
    )

    # 3. tgcalls: the camera capturer must hand frames to WGCallFrameBridge.
    capturer = "submodules/TgVoipWebrtc/tgcalls/tgcalls/platform/darwin/VideoCameraCapturer.mm"
    text = read(capturer)
    check(
        "TGCALLS_HAS_WG_CALL_FRAME_BRIDGE" in text,
        "{}: the WGCallFrameBridge include/guard is missing".format(capturer),
    )
    check(
        "copyProcessedPixelBuffer" in text,
        "{}: the WGCallFrameBridge frame hook is missing".format(capturer),
    )

    # 4. The default test suite must not name a target that does not exist.
    all_tests = read("Tests/AllTests/BUILD")
    check(
        '"//submodules/TgVoipWebrtc:TgCallsTests"' not in all_tests,
        "Tests/AllTests/BUILD still names //submodules/TgVoipWebrtc:TgCallsTests (no such target)",
    )
    for target in (
        "WGCoreTests",
        "WGSettingsUIModelTests",
        "WGFeaturesSharedTests",
        "WGAntiDeleteTests",
        "WGAppearanceChoicesTests",
        "WGCallRecordingModeTests",
        "WGAvatarCornersTests",
        "WGMessagesTests",
        "WGRegDateTests",
    ):
        check(target in all_tests, "Tests/AllTests/BUILD no longer runs {}".format(target))

    # 5. CI must run the host tests after the build.
    workflow = read(".github/workflows/build.yml")
    check(
        "Host unit tests (Wraithgram)" in workflow,
        ".github/workflows/build.yml does not run the Wraithgram host tests",
    )

    # 6. A device build must never accept Telegram's own credentials.
    config_check = read("build-system/WGConfigCheck.py")
    check(
        "if device:" in config_check and "TELEGRAM_API_HASH" in config_check,
        "build-system/WGConfigCheck.py no longer stops a device build on Telegram's api_id/api_hash",
    )

    if ERRORS:
        for error in ERRORS:
            print("ERROR: " + error, file=sys.stderr)
        return 1
    print("WG preflight: ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
