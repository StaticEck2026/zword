cd $(dirname "$0"); export HOME=$PWD/med; export PATH=$PATH:/usr/games
Xvfb :80 -screen 0 1024x960x24 >/dev/null 2>&1 & XP=$!; export DISPLAY=:80; sleep 1
mednafen -force_module sms -sound 0 -video.driver softfb coi.sms > med/logs 2>&1 & MP=$!
sleep 6; xdotool key F5; sleep 1; xdotool key F9; sleep 1; kill -INT $MP; wait $MP; kill $XP
