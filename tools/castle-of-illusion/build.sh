#!/bin/sh
# the small Master System and sound chip used for tracing
cd "$(dirname "$0")"
gcc -O2 -w -shared -fPIC -o libsms.so sms.c
gcc -O2 -w -shared -fPIC -o libpsg.so psg.c -lm
