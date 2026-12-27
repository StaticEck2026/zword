# library, app, and the same library for this computer, for the tests
cd $(dirname $0)/rs/android; P=/tmp/claude-0/s/646528821162/scratchpad; export ANDROID_JAR=$P/coi/adl/android-all-14.jar JAVA_JAR=/usr/lib/android-sdk/platforms/android-23/android.jar; unset JAVA_TOOL_OPTIONS
sh build-lib.sh && sh build-apk.sh
