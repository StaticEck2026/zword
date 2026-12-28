# library for this computer, classes, tests
P=${WORK:-..}; cd $P/bld/rs/android; unset JAVA_TOOL_OPTIONS _JAVA_OPTIONS
KINDS="x86_64-linux-android:x86_64" sh build-lib.sh | grep -A6 "^error"; mv ../target/apk/lib/x86_64/libblades.so ../../adl/jl/; rmdir ../target/apk/lib/x86_64
export SIGN_PASS=${SIGN_PASS:?} ANDROID_JAR=$P/coi/adl/android-all-14.jar JAVA_JAR=/usr/lib/android-sdk/platforms/android-23/android.jar; sh build-apk.sh | grep -i "error\|^Verifies"
cd ../../adl; javac -nowarn -d tc -cp ../rs/target/apk/work/classes:$(ls rob/lib/*.jar | tr '\n' ':')android-all-14.jar ../rs/android/test/AppTest.java One.java 2>&1 | grep -v "^Note\|^Picked" | head -20
