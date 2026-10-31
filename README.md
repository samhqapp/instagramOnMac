# Instagram on Mac

A source-only recipe that downloads Mac.apk, applies the tested Instagram fixes, builds it, and installs it on an Apple Silicon Mac.

The repository contains no Instagram APK, account data, media, logs, caches, signing keys, or local signing identity. Build output stays on an external drive.

## Install

Use macOS 26.4 or newer, Xcode Command Line Tools, Python 3, and Homebrew. Install the build dependencies:

```sh
brew install cmake openjdk@21 capstone libpng libvpx
./instagram-on-mac doctor
./instagram-on-mac install --apk /Volumes/Data/Instagram.xapk
```

Supply a trusted Instagram 445 package outside this repository. Use a complete XAPK when the app needs resource splits. The installer checks the package, version, cryptographic signatures, and pinned publisher certificates before installation.

The scripts download the latest **supported Mac.apk release** from its official GitHub release page. They do not claim to download an official Instagram APK: Meta does not provide a public, credential-free APK download through this recipe. An optional HTTPS `--apk-url` requires a known `--apk-sha256`.

Signing uses `MACAPK_SIGN_IDENTITY`, or the public signing identity of an existing local Mac.apk installation. A fresh installation needs a local signing identity. Keys are never exported or stored here. The scripts refuse ad-hoc signing.

## Update

```sh
./instagram-on-mac update --check
./instagram-on-mac update
```

Close running Mac.apk apps before installation. Updates replace runtime code and keep the existing Instagram data link. They do not uninstall Instagram, reset its data, copy credentials, or log out accounts. No script can prevent Instagram itself from expiring a session.

Runtime updates keep the installed Instagram package. Replacing an existing APK is blocked until its data migration and version-specific patches are verified. A newer upstream release also stops safely until its source pin and patches have been reviewed.

## Build without installing

```sh
./instagram-on-mac fetch
./instagram-on-mac build
./instagram-on-mac build --dry-run
./instagram-on-mac build --locked
```

Downloads use SHA-256 checks. Source is pinned to an immutable commit. Patches must apply exactly. Builds disable upstream live-bundle synchronization and use two native compile jobs by default. Installation verifies signatures and uses rollback for the host bundle and shared runtime.

`--locked` reproduces the pinned version even after upstream publishes a newer release; all checksum and signature checks remain active. It cannot be used with `update`. `--rebuild` forces recompilation instead of reusing a verified cached app. Local signatures and build timestamps mean artifacts are not byte-for-byte identical between machines.

The default work directory is `$AGENT_DATA_DIR/instagramOnMac`, or `/Volumes/External1TB/data/_custom/codex/instagramOnMac` when that variable is unset. Set `INSTAGRAM_ON_MAC_CACHE` or `--cache` to another external-drive directory. Keep this directory outside the repository. `MACAPK_APPDATA_ROOT` can select an external app-data parent for a first installation; existing data links take priority during normal updates.

For a first installation, app data defaults to `<external mount>/data/_custom/instagramOnMac/apps`, with support files beside it in `support`. These directories are separate from the build cache and agent workspace. Removing the build cache does not remove app data.

## Privacy checks

Media browsing shows only files selected through Browse. It does not scan Photos or other folders. Selected originals stay in place and open through read-only handles; edits must use separate output files. Missing files disappear from the browser without a folder search. Existing imported files remain on disk but are hidden from this selected-file list.

Selected MOV files use a cached MP4 for preview and editing. The cache uses the original file's identity, size, and modification time. Picking the unchanged file again reuses that MP4. Originals stay unchanged.

```sh
python3 -B scripts/check_privacy.py
python3 -B scripts/check_privacy.py --staged
python3 -B -m unittest discover -s tests -p '*test*.py'
```

The check rejects generated payloads, media, keys, personal paths, known credential formats, and local personal identifiers. It checks staged content and commit metadata without printing matched values. It reduces mistakes; it is not a proof that arbitrary source code is safe.

Git history uses a generic local maintainer identity. There is no configured public remote. Review the full staged diff and run the privacy check before committing or sharing changes.

Mac.apk runs Android code with your Mac user's file access; these scripts do not add a sandbox. Install only publisher-signed packages you trust. See [upstream's security notice](https://github.com/kksimp/Mac.apk#disclaimer).

## Sources and license

Mac.apk source and release pins are in [upstream.lock.json](upstream.lock.json). Publisher certificate pins come from [Instagram's official Android app links](https://www.instagram.com/.well-known/assetlinks.json). Tool downloads and their checksums are pinned separately.

The patches derive from [Mac.apk](https://github.com/kksimp/Mac.apk). This recipe and its patches use [AGPL-3.0-only](LICENSE). Upstream copyright, license, trademark, and third-party notices remain in the downloaded source and official app assets.
