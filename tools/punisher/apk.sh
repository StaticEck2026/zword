# apk.sh: library and app
P=.; cd $P/rs; export CARGO_TARGET_DIR=$P/t PYTHON=$P/../pyenv/bin/python ANDROID_JAR=$P/../coi/adl/android-all-14.jar JAVA_JAR=/usr/lib/android-sdk/platforms/android-23/android.jar
[ -n "$JAVA_ONLY" ] || sh android/build-lib.sh; sh android/build-apk.sh
