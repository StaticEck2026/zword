# rosters, teams, statistics, schedules -> csv
import sys,csv,os,datetime; sys.path.insert(0,'un'); import db
O='open/data/'; os.makedirs(O,exist_ok=True); I=lambda b:int.from_bytes(b,'big'); P='un/files/nhl98000.dbf'; d=open(P,'rb').read()
t={x[0]:x for x in db.tables(P)}; u={x[0]:x for x in db.tables('un/files/nhl98001.dbf')}; S=lambda o:d[o:d.find(b'\0',o)].decode('latin1').strip(); day=lambda v:(datetime.date(1899,12,31)+datetime.timedelta(v)).isoformat()
SK=dict(Overall=7,Speed=4,Acceleration=17,Agility=3,Balance=0,ShotPower=11,ShotAccuracy=22,ShotQuickness=16,ShootingBias=19,Passing=1,StickHandling=23,FaceOffs=18,Aggressiveness=2,Checking=10,Endurance=5,Intensity=9,Size=6,OffAwareness=21,DefAwareness=20)
def out(n,head,rows):
    w=csv.writer(open(O+n+'.csv','w',newline='',encoding='utf-8-sig')); w.writerow(head); w.writerows(rows); print(n,len(rows))
N=t[1][1]; T1,T2,T3=t[1][5],t[2][5],t[3][5]; T0=t[0][5]; nm=lambda k:(S(0x1145+I(T1[12*k+4:12*k+8])),S(0x1145+I(T1[12*k+8:12*k+12])))
team=[[S(0x230+I(T0[24*i+4*j:24*i+4*j+4])) for j in range(1,6)] for i in range(t[0][1])]; out('teams',['number','name','short','city','arena','place'],[[i]+x for i,x in enumerate(team)])
club={}; num={}; R=u[7][5]; ros=[]
for k in range(u[7][1]):
    if k>=len(team): break
    for o in range(0x54,196,4):
        v=I(R[196*k+o:196*k+o+4]); p=v&0x1fff
        if v and p<N: club.setdefault(p,[]).append(team[k][1]); num.setdefault(p,v>>21); ros.append([team[k][1],team[k][0],v>>21,*nm(p),p])
rows=[]; 
for k in range(N):
    w=I(T1[12*k:12*k+4]); h=T2[12*k:12*k+12].hex(); v=I(T2[12*k+6:12*k+8]); b,dr=I(T3[4*k:4*k+2]),I(T3[4*k+2:4*k+4]); f,l=nm(k); ht=54+(v&31)
    rows.append([k,f,l,'/'.join(club.get(k,[])),num.get(k,''),['?','C','LW','RW','D','G','?','?'][w>>18&7],day(b),'%d\'%d"'%(ht//12,ht%12),100+(v>>5&255),'R' if v>>13&1 else 'L','yes' if w>>30&1 else 'no',*(('','') if dr==0xffff else (dr>>7,1900+(dr&127)))]+[int(h[i],16) for i in SK.values()])
out('players',['number','first name','last name','teams','shirt','position','born','height','weight lb','shoots','visor','draft pick','draft year']+[k+' (0-15)' for k in SK],rows); out('rosters',['team','team name','shirt','first name','last name','player number'],ros)
s16=lambda v:v-65536 if v>32767 else v; sk=['games','goals','assists','points','plus minus','power play goals','short-handed goals','shots','penalty minutes']; gl=['games','minutes','goals-against average','goals against','save %','wins','losses','ties','shots against','goals','assists','points','shutouts']
for T,n in((8,'season_1997-98'),(9,'career')):
    A,B=[],[]
    for k in range(u[T][1]):
        v=[I(u[T][5][60*k+i:60*k+i+2]) for i in range(0,60,2)]; p=v[0]
        if p>=N: continue
        if I(T1[12*p:12*p+4])>>18&7==5:
            g=lambda a:a[:2]+[a[2]/100,a[3],a[4]/1000]+a[5:]; B.append([p,*nm(p)]+g(v[2:15])+g(v[16:29]))
        else: A.append([p,*nm(p)]+[s16(x) for x in v[2:11]]+[s16(x) for x in v[12:21]])
    out('skaters_'+n,['number','first name','last name']+sk+['play-off '+x for x in sk],A); out('goalies_'+n,['number','first name','last name']+gl+['play-off '+x for x in gl],B)
out('team_stats_1997-98',['team','games','wins','losses','ties','goals for','goals against']+['value %d (meaning not verified)'%i for i in range(7,29)],[[team[k][0]]+[I(u[10][5][112*k+i:112*k+i+2]) for i in range(0,56,2)] for k in range(27)])
def sched(b): return [[day(I(b[i+4:i+6])),'%02d:%02d'%(b[i+6],b[i+7]),team[b[i]][0],team[b[i+1]][0]] for i in range(0,len(b),8) if b[i]<len(team) and b[i+1]<len(team)]
q=sched(u[14][5][:8*1107]); out('schedule_full_season',['date','time (pm)','home','away'],q); print(q[:6]); out('schedule_short_season',['date','time (pm)','home','away'],sched(open('un/files/sched25.dbf','rb').read()))
