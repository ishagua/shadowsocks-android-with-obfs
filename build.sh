#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
: "${ANDROID_HOME:?Android SDK required}"
work=$(mktemp -d "$PWD/build.XXXXXX")
checkout() {
    git init -q "$work/$1"
    git -C "$work/$1" fetch --depth=1 "https://github.com/shadowsocks/$1.git" "$2"
    git -C "$work/$1" checkout --detach FETCH_HEAD
    git -C "$work/$1" submodule update --init --recursive --jobs 4
}
checkout shadowsocks-android ae28fd91931fe4d2d5aab044de9ceaf9ed07ad56
checkout simple-obfs-android e610947d8ee71d682229e06b9aaf2aa86901f3bc
main=$work/shadowsocks-android
jni=$work/simple-obfs-android/src/main/jni
git -C "$main" apply "$PWD/embedded.patch"
git -C "$main" apply "$PWD/route.patch"
git -C "$main" apply "$PWD/modes.patch"
git -C "$main" apply "$PWD/feedback.patch"
curl --fail --silent --show-error --location --retry 3 https://raw.githubusercontent.com/gfwlist/gfwlist/master/gfwlist.txt -o "$work/gfwlist.txt"
python3 generate.py "$work/gfwlist.txt" "$main/core/src/main/assets/acl/gfwlist.acl"
for file in china.txt china6.txt; do
    curl -fsSL --retry 3 "https://raw.githubusercontent.com/gaoyifan/china-operator-ip/ip-lists/$file" -o "$work/$file"
done
python3 china_acl.py "$main/core/src/main/assets/acl" "$work"
sed -i 's/include $(BUILD_SHARED_EXECUTABLE)/include $(BUILD_EXECUTABLE)/' "$jni/Android.mk"
"$ANDROID_HOME/ndk/27.2.12479018/ndk-build" -C "$jni/.." -j2 APP_ABI=arm64-v8a APP_PLATFORM=android-23 APP_CFLAGS="-fcommon -Wno-error=implicit-function-declaration -Wno-error=incompatible-pointer-types" APP_SUPPORT_FLEXIBLE_PAGE_SIZES=true
dest=$main/mobile/src/main/jniLibs/arm64-v8a
mkdir -p "$dest"
install -m755 "$jni/../libs/arm64-v8a/obfs-local" "$dest/libobfs-local.so"
(cd "$main" && bash gradlew :mobile:assembleDebug -PTARGET_ABI=arm64 -PCARGO_PROFILE=release --max-workers=2)
apk=$(find "$main/mobile/build/outputs/apk/debug" -name '*universal*.apk' -print -quit)
test -n "$apk" || { echo "No universal APK found"; exit 1; }
for name in obfs-local sslocal tun2socks; do
    unzip -p "$apk" "lib/arm64-v8a/lib$name.so" > "$work/$name"
    readelf -h "$work/$name" | grep AArch64
    readelf -l "$work/$name" | grep '/system/bin/linker64'
done
"$ANDROID_HOME/build-tools/36.0.0/apksigner" verify "$apk"
cp "$apk" Shadowsocks-Obfs-arm64-debug.apk

sha256sum Shadowsocks-Obfs-arm64-debug.apk
