"""Compile and run JVM unit tests for selected Android app logic without Android Studio."""

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


APP_DIR = Path(__file__).resolve().parent.parent
SOURCE_DIR = APP_DIR / "src" / "com" / "zerobuild" / "studio"
TEST_DIR = Path(__file__).resolve().parent
TEST_SOURCES = [
    TEST_DIR / "AndroidUnitTests.java",
    TEST_DIR / "InteractiveUnitTestDemo.java",
]


def find_android_jar():
    sdk_roots = [
        os.environ.get("ANDROID_SDK_ROOT"),
        os.environ.get("ANDROID_HOME"),
    ]
    local_app_data = os.environ.get("LOCALAPPDATA")
    if local_app_data:
        sdk_roots.append(str(Path(local_app_data) / "Android" / "Sdk"))

    for sdk_root in sdk_roots:
        if sdk_root:
            candidate = Path(sdk_root) / "platforms" / "android-34" / "android.jar"
            if candidate.is_file():
                return candidate

    raise FileNotFoundError(
        "Android SDK platform android-34 was not found. "
        "Set ANDROID_SDK_ROOT to your Android SDK directory."
    )


def run():
    javac = shutil.which("javac")
    java = shutil.which("java")
    if not javac or not java:
        raise FileNotFoundError("A JDK is required. Ensure java and javac are available on PATH.")

    android_jar = find_android_jar()
    sources = [
        SOURCE_DIR / "StorefrontRenderer.java",
        SOURCE_DIR / "LocalSaasServer.java",
        *TEST_SOURCES,
    ]
    for source in sources:
        if not source.is_file():
            raise FileNotFoundError(f"Java source was not found: {source}")

    with tempfile.TemporaryDirectory(prefix="zerobuild-android-tests-") as temp_dir:
        classes_dir = Path(temp_dir)
        compile_command = [
            javac,
            "--release",
            "11",
            "-classpath",
            str(android_jar),
            "-d",
            str(classes_dir),
            *[str(source) for source in sources],
        ]
        print("Compiling Android app functions and unit tests...", flush=True)
        subprocess.run(compile_command, check=True)

        classpath = os.pathsep.join((str(classes_dir), str(android_jar)))
        if len(sys.argv) > 1:
            if len(sys.argv) != 2 or sys.argv[1] != "--interactive":
                raise ValueError("Usage: run_tests.py [--interactive]")
            test_class = "com.zerobuild.studio.InteractiveUnitTestDemo"
            print("Starting interactive test demo...", flush=True)
        else:
            test_class = "com.zerobuild.studio.AndroidUnitTests"
            print("Running automated function test suites...", flush=True)
        subprocess.run(
            [
                java,
                "-classpath",
                classpath,
                test_class,
            ],
            check=True,
        )


if __name__ == "__main__":
    run()
