# makes punisher-one.apk from the library (build-lib.sh), the Java part and the icon.
# Needs: javac, aapt2, dalvik-exchange (or d8), zipalign, apksigner, and ANDROID_JAR = an android.jar of Android 14.
# If that jar holds only the android classes, JAVA_JAR = another android.jar for the java ones.
set -e
cd "$(dirname "$0")"; O=${CARGO_TARGET_DIR:-$PWD/../target}/android/apk; W=$(mktemp -d "$O/work.XXXX"); mkdir -p $W/classes; J=${ANDROID_JAR:?}
aapt2 compile --dir res -o $W/res.zip
aapt2 link -I "$J" --manifest AndroidManifest.xml -o $W/a.apk $W/res.zip
javac -nowarn -source 8 -target 8 -bootclasspath "$J:${JAVA_JAR:-$J}" -d $W/classes java/one/punisher/*.java 2>&1 | grep -v "^warning\|^Note\|^[0-9]* warning\|Picked up" || true
if command -v d8 >/dev/null; then d8 --min-api 21 --lib "$J" --output $W $(find $W/classes -name "*.class"); else dalvik-exchange --dex --output=$W/classes.dex $W/classes; fi
(cd $W && zip -q a.apk classes.dex && mkdir -p lib/arm64-v8a && cp ../lib/arm64-v8a/libpunisher.so lib/arm64-v8a/ && zip -qr a.apk lib)
zipalign -f -p 4 $W/a.apk $W/b.apk
[ -f key.p12 ] || keytool -genkeypair -keystore key.p12 -storetype PKCS12 -storepass punish -alias game -keyalg RSA -keysize 2048 -validity 10950 -dname "CN=Punisher One" 2>/dev/null
apksigner sign --ks key.p12 --ks-pass pass:punish --min-sdk-version 21 --out $O/punisher-one.apk $W/b.apk
apksigner verify --min-sdk-version 21 -v $O/punisher-one.apk | grep -E "^Verif|v[123]"; echo $W > $O/last; ls -l $O/punisher-one.apk
