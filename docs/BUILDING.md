# CustomGram · Kelsonya

Build the `customgram` branch on macOS. Match Xcode and Bazel to [`versions.json`](../versions.json). Windows can run the Python checks but cannot produce an iOS app.

## GitHub Actions

- **Compile check (simulator)**: select a runner with the required Xcode. No device credentials are needed.
- **Build IPA for re-signing**: set `TELEGRAM_API_ID` and `TELEGRAM_API_HASH` as repository secrets, then supply your bundle ID, build number and runner. Download `CustomGram-for-resign.ipa` from the workflow artifacts and sign it before installing.

## Local build

From the repository root, copy `build-system/wraithgram-configuration.example.json` to `build-system/wraithgram-configuration.json` if the latter does not already exist. The filenames are retained for compatibility. Keep the local file private. For a device, use your own bundle ID and API credentials from [my.telegram.org](https://my.telegram.org).

```sh
# Simulator
bash build-system/WGBuild.sh
# Device package for re-signing
bash build-system/WGBuildResign.sh 1
```

Output: `build-output/ipa/CustomGram-for-resign.ipa`. The distribution script `WGBuildRelease.sh` produces `CustomGram.ipa` with a configured signing environment.

## Checks

```sh
python3 build-system/WGPreflight.py
python3 -m unittest discover -s build-system/Make/tests
python3 Wraithgram/Strings/check.py --strict
```

See [integration notes](customgram-merge.md) for vendored dependencies and upstream revisions.
