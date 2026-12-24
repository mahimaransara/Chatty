#!/usr/bin/env python3
"""Applies Chatty's changes to a Jami Android checkout.

Every change must match exactly once. If a Jami update moves the code, the build
stops here instead of silently shipping without a safety setting.
"""
import pathlib
import re
import shutil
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

# A short class name in a layout resolves against the application ID, which would
# crash on the reactions screen now that the ID differs from Jami's code package.
replace(app / "src/main/res/layout/item_reaction_visualizer.xml",
        'app:layoutManager=".views.RtlGridLayoutManager"',
        'app:layoutManager="cx.ring.views.RtlGridLayoutManager"')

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

# --- Look: Chatty's icon, logo and colours ---
overlay = pathlib.Path(__file__).resolve().parent.parent / "overlay"
for source in overlay.rglob("*"):
    if source.is_file():
        target = root / source.relative_to(overlay)
        if not target.exists():
            sys.exit(f"{target}: overlay file has nothing to replace")
        shutil.copyfile(source, target)

# --- Name: "Jami" becomes "Chatty" in the text people read ---
# Web addresses (jami.net) stay: the app still uses Jami's public network.
JAMI = re.compile(r"(?<![./@_])Jami(?!\.net)")
CREDIT = "Chatty is built on Jami, free software developed and supported by"
renamed = 0
for strings in (app / "src/main/res").glob("values*/strings*.xml"):
    text = strings.read_text()
    out, count = re.subn(r">([^<]*)<", lambda m: ">" + JAMI.sub("Chatty", m.group(1)) + "<", text)
    if out != text:
        strings.write_text(out)
        renamed += 1
if not renamed:
    sys.exit("no strings were renamed")

values = app / "src/main/res/values/strings.xml"
# Credit to Jami's authors stays on the About page (GPL).
replace(values, "Chatty is free software developed and supported by", CREDIT)

repo = "https://github.com/mahimaransara/Chatty"
for name, url in (("app_website", repo),
                  ("app_website_contribute", f"<u>{repo}</u>"),
                  ("submit_issue_link", f"{repo}/issues")):
    text = values.read_text()
    pattern = rf'(<string name="{name}" translatable="false">)(.*?)(</string>)'
    text, count = re.subn(pattern, lambda m: m.group(1) + url + m.group(3), text)
    if count != 1:
        sys.exit(f"{values}: string {name} not found")
    values.write_text(text)

# No donation buttons that point at another project.
replace(root / "jami-android/libjamiclient/src/main/kotlin/net/jami/utils/DonationUtils.kt",
        "return System.currentTimeMillis() in startDonationTimeMillis until endDonationTimeMillis",
        "return false")

# --- Smaller, faster, non-debuggable test builds ---
# Signed with a throwaway test key. A Play Store release needs its own private key.
replace(gradle, "        release {\n            isMinifyEnabled = true\n",
        '        release {\n            signingConfig = signingConfigs.getByName("debug")\n            isMinifyEnabled = true\n')

print("Chatty changes applied.")
