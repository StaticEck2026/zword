# makes blades-of-steel-hd.apk from the libraries (build-lib.sh), the Java part and the icon.
# Needs: javac, aapt2, dalvik-exchange (or d8), zipalign, apksigner, and ANDROID_JAR = an android.jar of Android 14.
# If that jar holds only the android classes, JAVA_JAR = another android.jar for the java ones.
set -e
cd "$(dirname "$0")"; O=../target/apk; rm -rf $O/work; mkdir -p $O/work/classes; J=${ANDROID_JAR:?}
aapt2 compile --dir res -o $O/work/res.zip
aapt2 link -A assets -I "$J" --manifest AndroidManifest.xml -o $O/work/a.apk $O/work/res.zip
javac -nowarn -source 8 -target 8 -bootclasspath "$J:${JAVA_JAR:-$J}" -d $O/work/classes java/blades/steel/*.java 2>&1 | grep -v "^warning\|^Note\|^[0-9]* warning\|Picked up" || true
if command -v d8 >/dev/null; then d8 --min-api 21 --lib "$J" --output $O/work $(find $O/work/classes -name "*.class"); else dalvik-exchange --dex --output=$O/work/classes.dex $O/work/classes; fi
(cd $O/work && zip -q a.apk classes.dex && cp -r ../lib . && zip -qr a.apk lib)
zipalign -f -p 4 $O/work/a.apk $O/work/b.apk
[ -f key.p12 ] || keytool -genkeypair -keystore key.p12 -storetype PKCS12 -storepass "${SIGN_PASS:?}" -alias game -keyalg RSA -keysize 2048 -validity 10950 -dname "CN=Blades of Steel HD" 2>/dev/null
apksigner sign --ks key.p12 --ks-pass pass:${SIGN_PASS:?} --min-sdk-version 21 --out $O/blades-of-steel-hd.apk $O/work/b.apk
apksigner verify --min-sdk-version 21 -v $O/blades-of-steel-hd.apk | grep -E "^Verif|v[123]" 
