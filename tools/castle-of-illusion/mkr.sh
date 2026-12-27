cd "$(dirname "$0")"
python3 mkdata.py && python3 gen_rs.py || exit 1
(cd rust && cargo build --release -p check 2>&1 | grep -E "^(error|warning: unused)" -A6 | head -${1:-60})
grep -v "typedef void\|^fn ftab" cobj/zz_ftab.c | sed 's/#include "castle.h"/#include <stdint.h>\ntypedef uint8_t u8;typedef uint32_t u32;/' > ft.c
gcc -O2 -fPIC -w -c ft.c glue.c && gcc -O2 -g -fPIC -w -Dreset=emu_reset -c -std=gnu99 cmpr.c -o cmpr.o && gcc -shared -o libcmpr.so cmpr.o ft.o glue.o -Wl,--whole-archive rust/target/release/libcheck.a -Wl,--no-whole-archive -lpthread -ldl -lm && ls -la libcmpr.so
