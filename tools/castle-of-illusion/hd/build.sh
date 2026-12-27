# all versions of the HD game; ANDROID_JAR and JAVA_JAR as in rust/android/build-apk.sh
cd "$(dirname "$0")/rust"
cargo build --release -p castle-of-illusion
cargo build --release -p castle-of-illusion --target x86_64-pc-windows-gnu --target-dir target/win
sh web/build.sh; sh android/build-lib.sh; cd android && sh build-apk.sh
