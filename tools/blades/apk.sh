# library, app, for the processors named in KINDS (both kinds of tablet if none is named)
cd $(dirname $0)/rs/android; P=${WORK:-..}; export SIGN_PASS=${SIGN_PASS:?} ANDROID_JAR=$P/coi/adl/android-all-14.jar JAVA_JAR=/usr/lib/android-sdk/platforms/android-23/android.jar; unset JAVA_TOOL_OPTIONS
sh build-lib.sh && sh build-apk.sh
