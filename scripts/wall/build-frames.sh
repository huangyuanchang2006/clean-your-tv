#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../.."
D="${CYT_SDK_DIR:-/private/tmp/cyt-build-01a2ab0f}"
export JAVA_HOME="$D/amazon-corretto-17.jdk/Contents/Home"
api="$D/sdk/platforms/android-34/android.jar"
mkdir -p build/wall/classes
"$JAVA_HOME/bin/javac" --release 8 -classpath "$api" -d build/wall/classes scripts/wall/Frames.java
"$D/sdk/build-tools/34.0.0/d8" --lib "$api" --min-api 28 --output build/wall/frames.jar build/wall/classes/Frames.class
