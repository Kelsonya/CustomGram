<p align="center"><a href="README.md">English</a> · <a href="README_RU.md">Русский</a></p>

# CustomGram

**CustomGram is a personal, sideloaded iOS build.** It is Jerkgram 1.2.0 (Telegram-iOS 13.2)
with the Wraithgram feature system ported on top of it.

It is not an official Telegram app, is not affiliated with Telegram, Jerkgram or Wraithgram,
and is not distributed through any app store.

## What is inside

**Base — Jerkgram 1.2.0:**

- locally observed message context: edited-message history, recovered replies and media,
  a single "Time Machine" view of changes;
- additional privacy controls for read, typing and presence behaviour;
- the rest of Jerkgram's power-user additions.

**Ported from Wraithgram:**

- Ghost Mode: control over read receipts, typing and online status;
- anti-delete storage of incoming messages;
- message tools: forwarding/copying behaviour, translation, next-message navigation;
- interface: custom tab bar, labels, fonts, chat decorations, name-colour saturation;
- camera masks and round-video camera support;
- voice effects, equalizer and playback settings;
- network and proxy tools, including VLESS;
- profile export, local gifts, session backup, account registration-date estimate;
- security: chat lock, secret folder, passcode extras, screenshot/capture protection;
- the Wraithgram settings menu and localizations (en, ru, uk, ar).

The exact set depends on the build. This branch is a development branch, not a release.

## Building

- **GitHub Actions:** run **Actions → "Build IPA for re-signing"** with your bundle ID,
  build number and a runner that has the Xcode version from `versions.json`. Set the repository
  secrets `TELEGRAM_API_ID` and `TELEGRAM_API_HASH`. The artifact is an IPA for re-signing.
- **Locally:** macOS with the Xcode from `versions.json`; use `build-system/WGBuildResign.sh`
  with your own `api_id`/`api_hash`, bundle ID and signing identity.

The repository contains no signing certificates, provisioning profiles, keys, sessions or
`api_hash`. Builders provide their own. See [`docs/BUILDING.md`](docs/BUILDING.md) and
[`docs/customgram-merge.md`](docs/customgram-merge.md).

## Upstream and provenance

```text
Base        Jerkgram 1.2.0 source snapshot
Telegram    TelegramMessenger/Telegram-iOS, tag release-13.2
            commit 24638bc69bd083981b178dd1e7f921eebbf7fc46
Features    Wraithgram (github.com/Wraithgram/ios), commit 7ffb0fc4
Merge       docs/customgram-merge.md
```

`JERKGRAM_RELEASE.json` and `public-source-manifest.json` describe the upstream Jerkgram
`v1.2.0` snapshot, not this branch. See [`UPSTREAM.md`](UPSTREAM.md).

## License

CustomGram is distributed under the **GNU General Public License, version 2 or later**, like
the projects it is built from. The [`LICENSE`](LICENSE) file and all copyright notices in the
source tree are kept as they are; the project is not relicensed.

Third-party components keep their own licenses and notices, which remain alongside the
components and are indexed in [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).

CustomGram is an independent project. It is not affiliated with, endorsed by, or produced by
Telegram Messenger LLP, the Jerkgram project or the Wraithgram project. "Telegram" is a
trademark of its owner and is used here only to describe interoperability with the Telegram API.

You are responsible for complying with the Telegram API Terms of Service and with the law of
your country when you build or use this app.
