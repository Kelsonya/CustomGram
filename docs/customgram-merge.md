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

- Branding is still Jerkgram: `Telegram/BUILD` keeps the `JerkgramGlassReveal` primary icon,
  app name and URL schemes; Wraithgram's icon/plist branding was not switched on.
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

## Building

The build needs macOS. The ready workflow is **Actions → "Build IPA for re-signing"**
(`.github/workflows/build.yml`), with repository secrets `TELEGRAM_API_ID` and
`TELEGRAM_API_HASH`; the artifact is `Wraithgram-for-resign.ipa` (rename when branded).
Locally use `build-system/WGBuildResign.sh` the same way.
