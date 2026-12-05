# The default `Make.py test` suite. It used to name //submodules/TgVoipWebrtc:TgCallsTests, which
# does not exist in this tree, so the whole suite failed to build (CLAUDE.md, "Running tests").
#
# The Wraithgram host tests are pure Foundation/model tests: no simulator, no account, no
# PresentationStrings. They are the gate for the feature modules and for the host merge; the
# app-side ios_unit_test targets are still run individually with `Make.py test --target <label>`.
test_suite(
    name = "AllTests",
    tests = [
        "//Wraithgram/WGCore:WGCoreTests",
        "//Wraithgram/WGSettingsUI:WGSettingsUIModelTests",
        "//Wraithgram/Features/Shared:WGFeaturesSharedTests",
        "//Wraithgram/Features/AntiDelete:WGAntiDeleteTests",
        "//Wraithgram/Features/Appearance:WGAppearanceChoicesTests",
        "//Wraithgram/Features/CallsMedia:WGCallRecordingModeTests",
        "//Wraithgram/Features/Interface:WGAvatarCornersTests",
        "//Wraithgram/Features/Messages:WGMessagesTests",
        "//Wraithgram/Features/RegDate:WGRegDateTests",
    ],
    visibility = [
        "//visibility:public",
    ],
)