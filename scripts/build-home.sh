#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
ROOT="$PWD"
D="${CYT_SDK_DIR:-/private/tmp/cyt-build-01a2ab0f}"
export JAVA_HOME="$D/amazon-corretto-17.jdk/Contents/Home" ANDROID_HOME="$D/sdk" GRADLE_USER_HOME="$D/gradle" ANDROID_USER_HOME="$D/android"
test "$(git -C build/upstream rev-parse HEAD)" = 2e51b2920d3c1162cdc1cbbcb760ff745a34e29a
if git -C build/upstream apply --check "$ROOT/patches/mulan-family.patch" 2>/dev/null; then
    git -C build/upstream apply "$ROOT/patches/mulan-family.patch"
else
    git -C build/upstream apply --reverse --check "$ROOT/patches/mulan-family.patch"
fi
cmp .local/launcher-debug.keystore "$ANDROID_USER_HOME/debug.keystore"
cd build/upstream/launcher
cp "$ROOT/launcher/FamilyHome.java" app/src/main/java/com/gathin/tvhome/
extra=()
suffix=""
case "${1:-xiaomi-wake}" in
  xiaomi) id=com.ts.launcher ;;
  xiaomi-standby|xiaomi-wake)
    id=com.ts.launcher
    extra+=(-PlauncherProcessName=:home)
    suffix="-standby"
    if [[ "${1:-xiaomi-wake}" = xiaomi-wake ]]; then
      suffix="-wake"
      # Build in isolation so the normal and rollback APKs never include the wake receiver.
      tree=$(mktemp -d "$ROOT/build/mulan-wake.XXXXXX")
      git -C "$ROOT/build/upstream" archive HEAD launcher/ | tar -xf - -C "$tree"
      cd "$tree"
      patch -p1 -f < "$ROOT/patches/mulan-family.patch"
      patch -p1 -f < "$ROOT/launcher/wake/interaction.patch"
      cd launcher
      mkdir -p app/src/release
      cp "$ROOT/launcher/wake/AndroidManifest.xml" app/src/release/
      cp "$ROOT/launcher/FamilyHome.java" "$ROOT/launcher/wake/FamilyWake.java" app/src/main/java/com/gathin/tvhome/
    fi
    ;;
  standard) id=com.gathin.tvhome ;;
  *) exit 2 ;;
esac
mkdir -p app/src/main/res/drawable-nodpi
cp "$ROOT/launcher/art/alpine_lake.png" app/src/main/res/drawable-nodpi/
./gradlew --offline --no-daemon assembleRelease testReleaseUnitTest -PlauncherApplicationId="$id" ${extra[@]+"${extra[@]}"}
out="$ROOT/build/CleanYourTV-Duo-$id$suffix.apk"
cp app/build/outputs/apk/release/app-release.apk "$out"
"$ANDROID_HOME/build-tools/34.0.0/apksigner" verify --print-certs "$out" | grep 'certificate SHA-256'
"$ANDROID_HOME/build-tools/34.0.0/aapt" dump badging "$out" | grep -E '^package:|^sdkVersion:'
