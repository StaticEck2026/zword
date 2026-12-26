cd $(dirname "$0"); N=$1; export HOME=$PWD/medh$N; export PATH=$PATH:/usr/games
Xvfb :$((90+N)) -screen 0 1024x960x24 >/dev/null 2>&1 & XP=$!; export DISPLAY=:$((90+N)); sleep 1
mednafen -force_module sms -sound 0 -video.driver softfb -qtrecord $HOME/r.mov -qtrecord.vcodec png -qtrecord.h_double_threshold 0 -qtrecord.w_double_threshold 0 coi.sms > $HOME/log 2>&1 & MP=$!
sleep 4; for k in 0 1 2 3 4 5 6 7 8 9; do xdotool key $k; sleep .3; xdotool key F7; sleep 2; done; kill -INT $MP; wait $MP; kill $XP
