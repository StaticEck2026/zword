# makes nfl-challenge.apk from the library (build-lib.sh), the Java part, the icon and the game's data (GAME = what pack.py makes of the original game).
# Needs: javac, aapt2, dalvik-exchange (or d8), zipalign, apksigner, and ANDROID_JAR = an android.jar of Android 14.
# If that jar holds only the android classes, JAVA_JAR = another android.jar for the java ones. SIGN_PASS = for the key.
set -e
G=$(realpath ${GAME:?}); cd "$(dirname "$0")"; O=${CARGO_TARGET_DIR:-$PWD/target}/android/apk; W=$O/work; rm -rf "$O/work"; mkdir -p $W/classes $W/assets; J=${ANDROID_JAR:?}
[ "$(head -c 4 "$G")" = NFL1 ] || { echo "that is not the game"; exit 1; }
ln -s "$G" $W/assets/game.dat
aapt2 compile --dir res -o $W/res.zip
aapt2 link -0 dat -I "$J" --manifest AndroidManifest.xml -A $W/assets -o $W/a.apk $W/res.zip
javac -nowarn -source 8 -target 8 -bootclasspath "$J:${JAVA_JAR:-$J}" -d $W/classes java/nfl/challenge/*.java 2>&1 | grep -v "^warning\|^Note\|^[0-9]* warning\|Picked up" || true
if command -v d8 >/dev/null; then d8 --min-api 21 --lib "$J" --output $W $(find $W/classes -name "*.class"); else dalvik-exchange --dex --output=$W/classes.dex $W/classes; fi
(cd $W && zip -q a.apk classes.dex && mkdir -p lib/arm64-v8a && cp ../lib/arm64-v8a/libnfl.so lib/arm64-v8a/ && zip -qr a.apk lib)
zipalign -f -p 4 $W/a.apk $W/b.apk
[ -f key.p12 ] || keytool -genkeypair -keystore key.p12 -storetype PKCS12 -storepass ${SIGN_PASS:?} -alias game -keyalg RSA -keysize 2048 -validity 10950 -dname "CN=Challenge" 2>/dev/null
apksigner sign --ks key.p12 --ks-pass env:SIGN_PASS --min-sdk-version 21 --out $O/nfl-challenge.apk $W/b.apk
apksigner verify --min-sdk-version 21 -v $O/nfl-challenge.apk | grep -E "^Verif|v[123]"; ls -l $O/nfl-challenge.apk
