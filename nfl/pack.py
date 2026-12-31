# pack.py OUT : the game's own files for the app: name, length, bytes (first "all/", then the roster sets)
import os,struct,sys
B='base/nfl-challenge/nfl/';F=[]
def add(d,src,skip=()):
    for n in sorted(os.listdir(src)):
        p=os.path.join(src,n)
        if os.path.isfile(p) and not n.upper().endswith(skip):F.append((d+'/'+n.upper(),open(p,'rb').read()))
SK=('.COM','.EXE','.LOG','.TXT','.HTML','.BAT','.DOC','.ME','.ME2','.ROS','.CHR')
teams={n.upper() for n in os.listdir(B+'84')}
for n in sorted(os.listdir('g84')):
    p='g84/'+n
    if os.path.isfile(p) and n.upper() not in teams and n.upper()!='XNOR.INT' and (n.upper()=='NFL.EXE' or not n.upper().endswith(SK)):F.append(('ALL/'+n.upper(),open(p,'rb').read()))
add('ALL/PRESETS','g84/PRESETS')
add('84',B+'84',SK);add('84','orig/COLOR84',SK);add('89',B+'89',SK);add('GREATS',B+'Greats',SK)
if os.path.exists('book.txt'):F.append(('MAP/BOOK',open('book.txt','rb').read()))
o=b'NFL1'+struct.pack('<I',len(F))
for n,d in F:o+=struct.pack('<HI',len(n),len(d))+n.encode()+d
open(sys.argv[1],'wb').write(o);print(len(F),len(o));print(' '.join(n for n,d in F if n.startswith('ALL')))
