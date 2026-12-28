# OUT: clips one after the other, and the sound
python3 - <<'P'
import sys;sys.path.insert(0,"trl");import plan
open("trl/list.txt","w").write("".join("file c/%s.mp4\n"%n for n,_ in plan.S))
P
ffmpeg -v error -y -f concat -i trl/list.txt -i trl/sound.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -movflags +faststart $1
ffprobe -v error -count_packets -show_entries stream=codec_name,nb_read_packets,duration:format=duration,size -of csv $1
