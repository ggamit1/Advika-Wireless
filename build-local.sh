#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
case "${1:---local-test}" in
  --android-sdk)
    if [[ -x ./gradlew ]]; then runner=(./gradlew); elif command -v gradle >/dev/null; then runner=(gradle); else
      echo "Install Gradle 8.9 or open the project in Android Studio first." >&2; exit 1
    fi
    "${runner[@]}" :app:assembleDebug
    printf 'APK: %s\n' "$PWD/app/build/outputs/apk/debug/app-debug.apk"
    ;;
  --local-test)
    python3 -c 'import cryptography' || { echo 'Run: python3 -m pip install cryptography (in a virtual environment)' >&2; exit 1; }
    python3 tools/build.py
    python3 tools/verify.py
    if command -v node >/dev/null; then node test.js; fi
    printf 'APK: %s\n' "$PWD/AdvikaWireless.apk"
    ;;
  *) echo "Usage: bash build-local.sh [--local-test|--android-sdk]" >&2; exit 2 ;;
esac
