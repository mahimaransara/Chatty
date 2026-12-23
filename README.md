# Chatty

Private Android chat with no server of its own: messages, calls and groups between phones.

Chatty is a modified version of [Jami](https://jami.net) by Savoir-faire Linux, under the GNU GPL v3 or later (see [LICENSE](LICENSE)). It is not affiliated with or endorsed by the Jami project. Modified from December 2026.

**Status: early test builds. Do not rely on it for sensitive conversations yet.** See [docs/SECURITY.md](docs/SECURITY.md).

## Get a test APK

Open **Actions**, pick the latest successful **Build test APK** run, and download `chatty-test-apk`.

## How this repository works

It holds only Chatty's changes. `upstream.env` pins the exact Jami source versions, and `scripts/apply_changes.py` lists every change. To get the full source:

```sh
./scripts/prepare.sh build
```

Never commit signing keys or passwords here. This repository is public.
