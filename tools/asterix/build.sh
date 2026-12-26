#!/bin/sh
# the small Master System and sound chip used for tracing
cd "$(dirname "$0")"
gcc -O2 -w -shared -fPIC -o libsms.so sms.c
gcc -O2 -w -shared -fPIC -o libpsg.so psg.c -lm
# the same with a mark for pictures in which the game was not ready in time (lag.py)
sed 's/if(l==192)S.vst|=0x80;/if(l==192){lagf=S.ram[0x61]==0;S.vst|=0x80;}/; s/^int runframe(int draw){/int lagf;int lagged(void){return lagf;}\n&/' sms.c > sms_lag.c
gcc -O2 -w -shared -fPIC -o libsmslag.so sms_lag.c
