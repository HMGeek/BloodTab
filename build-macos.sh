#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p build

# 与 Windows 使用相同的固定版本和 SHA-256。
fetch_header() {
  local name="$1" url="$2" digest="$3"
  if [[ ! -f "build/$name" ]]; then
    curl -fLsS --max-time 40 "$url" -o "build/$name"
  fi
  echo "$digest  build/$name" | shasum -a 256 -c -
}

fetch_header json.hpp https://raw.githubusercontent.com/nlohmann/json/v3.12.0/single_include/nlohmann/json.hpp aaf127c04cb31c406e5b04a63f1ae89369fccde6d8fa7cdda1ed4f32dfc5de63
fetch_header yyjson.c https://raw.githubusercontent.com/ibireme/yyjson/0.12.0/src/yyjson.c ac2e9bbb2e2d9149d90878d40506a1d624fa0b33c979a11b61075c54782c6d6a
fetch_header yyjson.h https://raw.githubusercontent.com/ibireme/yyjson/0.12.0/src/yyjson.h 175867c5493a5df648cec566717fa1c29aa2f6096f5f0cf1efad0b65e1f6d7b3

export MACOSX_DEPLOYMENT_TARGET=15.0
xcrun clang -Os -DYYJSON_DISABLE_WRITER=1 -c build/yyjson.c -o build/yyjson.o
xcrun clang++ -x objective-c++ -fobjc-arc -std=c++17 -Os -Ibuild -c bridge.cpp -o build/bridge.o
xcrun libtool -static -o build/libbridge.a build/bridge.o build/yyjson.o
blood build bloodtab.main -o build/bloodtab
codesign --force --sign - build/bloodtab
codesign --verify --strict build/bloodtab
file build/bloodtab
