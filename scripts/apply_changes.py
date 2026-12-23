#!/usr/bin/env python3
"""Applies Chatty's changes to a Jami Android checkout.

Every change must match exactly once. If a Jami update moves the code, the build
stops here instead of silently shipping without a safety setting.
"""
import pathlib
import sys

APP_ID = "io.github.mahimaransara.chatty"
root = pathlib.Path(sys.argv[1])
app = root / "jami-android/app"


def replace(path, old, new):
    text = path.read_text()
    count = text.count(old)
    if count != 1:
        sys.exit(f"{path}: expected 1 match, found {count}: {old!r}")
    path.write_text(text.replace(old, new))


# --- Identity: a separate app from Jami ---
gradle = app / "build.gradle.kts"
replace(gradle, "        minSdk = 26\n", f'        applicationId = "{APP_ID}"\n        minSdk = 26\n')
replace(gradle, '"-DJAMI_DATADIR=/data/data/$namespace/files"', f'"-DJAMI_DATADIR=/data/data/{APP_ID}/files"')
replace(app / "src/main/AndroidManifest.xml",
        'android:authorities="cx.ring.file_provider"',
        'android:authorities="${applicationId}.file_provider"')
replace(app / "src/main/res/values/strings.xml",
        '<string name="app_name" translatable="false">Jami</string>',
        '<string name="app_name" translatable="false">Chatty</string>')

# --- Safer defaults (each can still be changed in Settings) ---
prefs = app / "src/main/java/cx/ring/services/SharedPreferencesServiceImpl.kt"
# Block screenshots and screen recording of the app.
replace(prefs, "getBoolean(PREF_BLOCK_RECORD, false)", "getBoolean(PREF_BLOCK_RECORD, true)")
# Link previews contact the linked website, which reveals the phone's IP address.
replace(prefs, "getBoolean(PREF_LINK_PREVIEWS, true)", "getBoolean(PREF_LINK_PREVIEWS, false)")
# No Jami donation prompt inside a different app.
replace(prefs, "getBoolean(PREF_DONATION_REMINDER_VISIBILITY, true)",
        "getBoolean(PREF_DONATION_REMINDER_VISIBILITY, false)")

# --- No Huawei SDK (closed source) ---
top = root / "jami-android/build.gradle.kts"
repo = '        maven { url = uri("https://developer.huawei.com/repo/") }\n'
text = top.read_text()
if text.count(repo) != 2:
    sys.exit(f"{top}: expected 2 Huawei repositories")
top.write_text(text.replace(repo, ""))
replace(top, "        classpath(libs.huawei.agconnect)\n", "")

text = gradle.read_text()
for start, end in (
    ('        create("withHuaweiPush") {\n', "\n        }\n"),
    ("if (buildHuawei) {\n", "\n}\n"),
):
    if text.count(start) != 1:
        sys.exit(f"{gradle}: expected 1 match: {start!r}")
    head, tail = text.split(start)
    text = head + tail.split(end, 1)[1]
lines = [l for l in text.split("\n")
         if not l.startswith("val buildHuawei") and '"withHuaweiPushImplementation"' not in l]
gradle.write_text("\n".join(lines))

print("Chatty changes applied.")
