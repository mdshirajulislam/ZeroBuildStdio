"""1-Click Python Build Script to compile ZeroBuildStdio.apk using installed Android SDK & JDK."""

import os
import shutil
import subprocess
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APP_DIR = os.path.join(ROOT, "android_app")
BUILD_DIR = os.path.join(APP_DIR, "build")
ASSETS_DIR = os.path.join(APP_DIR, "assets")
OUT_APK = os.path.join(ROOT, "ZeroBuildStdio.apk")

SDK_DIR = os.path.join(os.environ.get("LOCALAPPDATA", ""), "Android", "Sdk")
BUILD_TOOLS = os.path.join(SDK_DIR, "build-tools", "36.0.0")
ANDROID_JAR = os.path.join(SDK_DIR, "platforms", "android-34", "android.jar")

AAPT2 = os.path.join(BUILD_TOOLS, "aapt2.exe")
D8 = os.path.join(BUILD_TOOLS, "d8.bat")
ZIPALIGN = os.path.join(BUILD_TOOLS, "zipalign.exe")
APKSIGNER = os.path.join(BUILD_TOOLS, "apksigner.bat")


def run(cmd, cwd=None):
    print(">>", " ".join(cmd))
    res = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if res.stdout:
        print(res.stdout.strip())
    if res.returncode != 0:
        print(res.stderr.strip(), file=sys.stderr)
        raise RuntimeError(f"Command failed ({res.returncode}): {' '.join(cmd)}")
    return res


def export_mobile_dashboard():
    sys.path.insert(0, ROOT)
    from dashboard_renderer import get_dashboard_html

    html = get_dashboard_html()
    os.makedirs(ASSETS_DIR, exist_ok=True)
    out_path = os.path.join(ASSETS_DIR, "dashboard.html")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"Exported mobile-ready dashboard.html ({len(html)} chars)")


def find_keytool():
    kt = shutil.which("keytool")
    if kt:
        return kt
    java_home = os.environ.get("JAVA_HOME")
    if java_home:
        cand = os.path.join(java_home, "bin", "keytool.exe")
        if os.path.exists(cand):
            return cand
    res = subprocess.run(["java", "-XshowSettings:properties", "-version"], capture_output=True, text=True)
    for line in (res.stderr + "\n" + res.stdout).splitlines():
        if "java.home" in line and "=" in line:
            jh = line.split("=", 1)[1].strip()
            cand = os.path.join(jh, "bin", "keytool.exe")
            if os.path.exists(cand):
                return cand
    raise FileNotFoundError("Could not locate keytool.exe in PATH or JDK home")


def build_apk():
    export_mobile_dashboard()

    if os.path.exists(BUILD_DIR):
        shutil.rmtree(BUILD_DIR)
    gen_dir = os.path.join(BUILD_DIR, "gen")
    obj_dir = os.path.join(BUILD_DIR, "obj")
    dex_dir = os.path.join(BUILD_DIR, "dex")
    res_flat = os.path.join(BUILD_DIR, "res_flat")
    for d in (gen_dir, obj_dir, dex_dir, res_flat):
        os.makedirs(d, exist_ok=True)

    # 1. Compile resources with aapt2
    res_zip = os.path.join(BUILD_DIR, "compiled_res.zip")
    run([AAPT2, "compile", "--dir", os.path.join(APP_DIR, "res"), "-o", res_zip])

    # 2. Link resources + assets into base APK & generate R.java
    unaligned_apk = os.path.join(BUILD_DIR, "unaligned.apk")
    run([
        AAPT2, "link",
        "-I", ANDROID_JAR,
        "--manifest", os.path.join(APP_DIR, "AndroidManifest.xml"),
        "-A", ASSETS_DIR,
        "--java", gen_dir,
        "-o", unaligned_apk,
        res_zip,
    ])

    # 3. Compile Java sources
    java_files = []
    for base in (os.path.join(APP_DIR, "src"), gen_dir):
        for root_p, _, files in os.walk(base):
            for fn in files:
                if fn.endswith(".java"):
                    java_files.append(os.path.join(root_p, fn))

    run([
        "javac", "--release", "11",
        "-classpath", ANDROID_JAR,
        "-d", obj_dir,
        *java_files,
    ])

    # 4. Convert .class files to classes.dex with d8
    class_files = []
    for root_p, _, files in os.walk(obj_dir):
        for fn in files:
            if fn.endswith(".class"):
                class_files.append(os.path.join(root_p, fn))

    run([D8, "--min-api", "24", "--lib", ANDROID_JAR, "--output", dex_dir, *class_files])

    # 5. Add classes.dex into unaligned APK
    with zipfile.ZipFile(unaligned_apk, "a", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.write(os.path.join(dex_dir, "classes.dex"), "classes.dex")

    # 6. Zipalign
    aligned_apk = os.path.join(BUILD_DIR, "aligned.apk")
    run([ZIPALIGN, "-f", "-p", "4", unaligned_apk, aligned_apk])

    # 7. Generate signing keystore if not exists
    keytool_bin = find_keytool()
    keystore = os.path.join(APP_DIR, "zerobuild_release.jks")
    if not os.path.exists(keystore):
        run([
            keytool_bin, "-genkeypair", "-v",
            "-keystore", keystore,
            "-alias", "zerobuild",
            "-keyalg", "RSA", "-keysize", "2048", "-validity", "10000",
            "-storepass", "zerobuild2026", "-keypass", "zerobuild2026",
            "-dname", "CN=ZeroBuildStdio, OU=BUBT CSE, O=ZeroBuildStdio, L=Dhaka, ST=Dhaka, C=BD",
        ])

    # 8. Sign APK
    run([
        APKSIGNER, "sign",
        "--ks", keystore,
        "--ks-key-alias", "zerobuild",
        "--ks-pass", "pass:zerobuild2026",
        "--key-pass", "pass:zerobuild2026",
        "--out", OUT_APK,
        aligned_apk,
    ])

    # 9. Verify APK signature & metadata
    run([APKSIGNER, "verify", "--verbose", OUT_APK])
    run([AAPT2, "dump", "badging", OUT_APK])
    size_kb = os.path.getsize(OUT_APK) / 1024.0
    print(f"\nSUCCESS! Built signed Android APK: {OUT_APK} ({size_kb:.1f} KB)")


if __name__ == "__main__":
    build_apk()
