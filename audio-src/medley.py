# Medley orquestral: We Wish You a Merry Christmas + Jingle Bells + Joy to the World
# Melodias em domínio público. Instrumentos gravados: FluidR3 GM (licença MIT).
import mido, random, sys
random.seed(25)
TPB=480
mid=mido.MidiFile(ticks_per_beat=TPB)
ev=[]; tempo=[]
PC={'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}
def nn(s): return 12*(int(s[-1])+1)+PC[s[0]]+(1 if '#' in s else 0)
I=dict(cel=(0,8,88,50),glock=(1,9,62,82),harp=(2,46,92,40),str=(3,48,92,64),pizz=(4,45,92,76),choir=(5,52,74,64),
 horn=(6,60,84,44),flute=(7,73,82,58),perc=(9,0,84,64),timp=(8,47,96,64),bells=(10,14,70,88),bass=(11,43,92,70),
 tpt=(12,56,72,76),cello=(13,42,86,72),oboe=(14,68,74,54),trem=(15,44,60,60))
def play(ins,p,t,d,v,leg=.95,h=.012):
    if isinstance(p,str): p=nn(p)
    ch=I[ins][0]; t=max(0,t+random.uniform(0,h)); v=int(max(8,min(118,v+random.uniform(-4,4))))
    ev.append((t,1,ch,p,v)); ev.append((t+d*leg,0,ch,p,0))
CH={'G':[7,11,2],'C':[0,4,7],'D':[2,6,9],'D7':[2,6,9,0],'A7':[9,1,4,7],'A':[9,1,4],'Em':[4,7,11],'B7':[11,3,6,9],'Am':[9,0,4]}
def voic(c,lo,n):
    out=[];p=lo
    while len(out)<n:
        if p%12 in CH[c]: out.append(p)
        p+=1
    return out
def root(c,lo=31):
    p=lo
    while p%12!=CH[c][0]: p+=1
    return p
def under(p,c):
    q=p-3
    while q%12 not in CH[c]: q-=1
    return q
def mel(ins,seq,t,v,octv=0,leg=.95):
    for n,d in seq:
        if n!='-': play(ins,nn(n)+12*octv,t,d,v,leg)
        t+=d
def harm(ins,seq,t,v,chord_at,octv=0):
    x=0
    for n,d in seq:
        if n!='-': play(ins,under(nn(n),chord_at(x))+12*octv,t,d,v)
        x+=d;t+=d
q,e=1,.5
WV=[('G4',q),('G4',e),('A4',e),('G4',e),('F#4',e),('E4',q),('E4',q),('E4',q),('A4',q),('A4',e),('B4',e),('A4',e),('G4',e),('F#4',q),('D4',q),('D4',q),
    ('B4',q),('B4',e),('C5',e),('B4',e),('A4',e),('G4',q),('E4',q),('D4',e),('D4',e),('E4',q),('A4',q),('F#4',q),('G4',2),('D4',q)]
WVC=['G','C','A7','D','B7','Em',('Am','D7'),'G']
WC=[('G4',q),('G4',q),('G4',q),('F#4',2),('F#4',q),('G4',q),('F#4',q),('E4',q),('D4',2),('A4',q),('B4',q),('A4',q),('G4',q),('D5',q),('D4',q),('D4',e),('D4',e),('E4',q),('A4',q),('F#4',q),('G4',2),('D4',q)]
WCC=['G','D','A7','D','G','G',('Am','D7'),'G']
def ch3(cs):
    def f(x):
        c=cs[min(len(cs)-1,int(x//3))]
        return c if isinstance(c,str) else (c[0] if x%3<1 else c[1])
    return f
def arp(ins,c,t,v,lo,pat,step):
    vs=voic(c,lo,6)
    for i,k in enumerate(pat): play(ins,vs[k],t+i*step,step*2.2,v,1)
T=0
tempo.append((0,112))
# ---- introdução: harpa sobe, sinos e coro
for i,p in enumerate(voic('G',43,14)): play('harp',p,i*.16,3,46+i*3,1)
for c,t in (('G',0),('D7',3)):
    for p in voic(c,55,4): play('choir',p,t,3,50); play('str',p,t,3,44)
play('bass',root('G'),0,3,55); play('bass',root('D7'),3,3,55)
for p,t in (('G5',2.2),('D6',2.7),('B5',3.2),('G6',3.7),('A5',4.2),('F#6',4.7)): play('glock',p,t,2,58)
play('bells','D5',3,3,56); play('cel','D5',5,1,62)
T=6; tempo.append((T,150))
# ---- estrofe 1: celesta + pizzicato
def wewish(T,seq,cs,lvl):
    f=ch3(cs)
    if lvl==1:
        mel('cel',seq,T,84,1); mel('glock',seq,T,34,1); mel('flute',seq,T,40,1)
    if lvl==2:
        mel('str',seq,T,82,1); mel('oboe',seq,T,62,0); harm('str',seq,T,60,f,1); mel('cel',seq,T,50,2)
    if lvl==3:
        mel('str',seq,T,96,1); mel('flute',seq,T,84,2); harm('horn',seq,T,72,f,0); mel('horn',seq,T,74,0); harm('str',seq,T,72,f,1); mel('glock',seq,T,54,1); mel('choir',seq,T,72,1)
    for b in range(8):
        t=T+3*b; c0=f(3*b); c1=f(3*b+1)
        play('bass' if lvl>1 else 'pizz',root(c0,31 if lvl>1 else 40),t,1 if lvl<3 else 1.6,70+lvl*7)
        for k,c in ((1,c1),(2,c1)):
            for p in voic(c,57,3): play('pizz',p,t+k,.5,50+lvl*8)
        arp('harp',c1,t,38+lvl*6,55,[0,1,2,3,4,3],.5)
        play('perc',83,t,.4,34+lvl*8); play('perc',83,t+1,.4,22+lvl*6); play('perc',83,t+2,.4,24+lvl*6)
        if lvl>1:
            for p in voic(c0 if c0==c1 else c1,50,3): play('cello',p,t,2.9,46+lvl*7)
        if lvl==3 and b%2==0: play('timp',root(c0,38),t,1,76)
    return T+24
T=wewish(T,WV,WVC,1)
T=wewish(T,WC,WCC,2)
play('timp','D3',T-1,.5,70);play('timp','D3',T-.5,.5,84); play('perc',49,T,3,50)
T=wewish(T,WV[:-1]+[('-',1)],WVC,3)
# ---- Jingle Bells
tempo.append((T,176))
JA=[('B4',1),('B4',1),('B4',2),('B4',1),('B4',1),('B4',2),('B4',1),('D5',1),('G4',1.5),('A4',.5),('B4',4)]
JB=[('C5',1),('C5',1),('C5',1.5),('C5',.5),('C5',1),('B4',1),('B4',1),('B4',.5),('B4',.5),('B4',1),('A4',1),('A4',1),('B4',1),('A4',2),('D5',2)]
JC=[('C5',1),('C5',1),('C5',1.5),('C5',.5),('C5',1),('B4',1),('B4',1),('B4',.5),('B4',.5),('D5',1),('D5',1),('C5',1),('A4',1),('G4',4)]
JS=JA+JB+JA+JC; JCC=['G','G','G','G','C','G','A7','D7','G','G','G','G','C','G','D7','G']
jf=lambda x:JCC[min(15,int(x//4))]
def jingle(T,lvl):
    if lvl==1:
        mel('pizz',JS,T,92,1,.5); mel('cel',JS,T,78,1); mel('glock',JS,T,48,1); mel('oboe',JS,T,56,0,.6)
    else:
        mel('str',JS,T,98,1,.85); mel('tpt',JS,T,66,0,.7); harm('horn',JS,T,72,jf); harm('str',JS,T,74,jf,1); mel('flute',JS,T,78,2); mel('glock',JS,T,58,1)
        run=['D6','E6','F#6','G6','A6','B6','C7','D7']
        for b in (3,11):
            for i,p in enumerate(run): play('flute',p,T+4*b+2+i*.25,.25,62)
    for b in range(16):
        t=T+4*b;c=JCC[b]
        play('bass',root(c),t,1,86);play('bass',root(c)+7 if root(c)+7<47 else root(c)-5,t+2,1,78)
        for k in (1,3):
            for p in voic(c,57,3): play('pizz',p,t+k,.4,58+lvl*8)
        for k in range(8): play('perc',83,t+k*.5,.3,(58 if k%2==0 else 34)+lvl*5)
        if b in(3,11) and lvl==1: arp('harp',c,t+1,60,62,[0,1,2,3,4,5],.5)
        if lvl==2:
            for p in voic(c,52,4): play('cello',p,t,3.8,52); 
            for p in voic(c,64,3): play('choir',p,t,3.9,58)
            if b%4==0: play('timp',root(c,38),t,1,84)
    return T+64
T=jingle(T,1); play('perc',49,T,3,54); T=jingle(T,2)
# ---- ponte A7 -> Joy to the World em Ré
tempo.append((T,92))
for i,p in enumerate(voic('A7',45,16)): play('harp',p,T+i*.11,2,60+i*2,1)
for p in voic('A7',57,4): play('trem',p,T,2,70); play('choir',p,T,2,66); play('horn',p-12,T,2,64)
for i in range(16): play('timp','A2',T+i*.125,.125,40+i*4)
play('bass','A1',T,2,80); T+=2
J=[('D5',1),('C#5',.75),('B4',.25),('A4',1.5),('G4',.5),('F#4',1),('E4',1),('D4',1.5),('A4',.5),('B4',1.5),('B4',.5),('C#5',1.5),('C#5',.5),('D5',1.5),('D5',.5),
 ('D5',.5),('C#5',.5),('B4',.5),('A4',.5),('A4',.75),('G4',.25),('F#4',.5),('D5',.5),('D5',.5),('C#5',.5),('B4',.5),('A4',.5),('A4',.75),('G4',.25),('F#4',.5),('F#4',.5),
 ('F#4',.5),('F#4',.5),('F#4',.5),('F#4',.25),('G4',.25),('A4',1.5),('G4',.25),('F#4',.25),('E4',.5),('E4',.5),('E4',.5),('E4',.25),('F#4',.25),('G4',1.5),('F#4',.25),('E4',.25),
 ('D4',.5),('D5',1),('B4',.5),('A4',.75),('G4',.25),('F#4',.5),('G4',.5),('F#4',1),('E4',1),('D4',3)]
JH=['D','D','D','D','D','A7','D','D','G','G','A','A']+['D']*14+['A7']*4+['D','G','D','D','D','A7','D','D','D']
assert sum(d for _,d in J)==39 and len(JH)==39 and sum(d for _,d in JS)==64 and sum(d for _,d in WV)==24 and sum(d for _,d in WC)==24
hf=lambda x:JH[min(len(JH)-1,int(x))]
mel('str',J,T,102,1);mel('str',J,T,84,0);mel('tpt',J,T,84,0);harm('tpt',J,T,66,hf);harm('horn',J,T,80,hf);mel('choir',J,T,88,1);harm('choir',J,T,74,hf,1);mel('flute',J,T,70,2);mel('glock',J,T,50,1)
play('perc',49,T,4,76)
for x in range(36):
    c=JH[x]; play('bass',root(c),T+x,.95,92); play('cello',root(c,43),T+x,.95,80)
    for p in voic(c,57,3): play('str',p,T+x,.95,62)
    arp('harp',c,T+x,52,62,[0,2,4,3],.25)
    play('perc',83,T+x,.4,52);play('perc',83,T+x+.5,.4,34)
    if x%2==0: play('timp',root(c,38),T+x,.8,84)
    if x%4==0: play('bells',root(c,62),T+x,3,66)
tempo.append((T+34,80)); T+=36
for p in voic('D',38,9): play('str',p,T,5,84); 
for p in voic('D',62,4): play('choir',p,T,5,76); play('horn',p-12,T,4.5,78)
for i,p in enumerate(voic('D',50,15)): play('harp',p,T+i*.12,4,64+i,1)
for i,p in enumerate(('D6','A6','F#6','D7')): play('glock',p,T+1+i*.5,3,56)
play('timp','D2',T,3,96); play('perc',49,T,4,66); play('bells','D5',T,4,74)
END=T+7
tr=mido.MidiTrack(); mid.tracks.append(tr)
msgs=[(0,-2,mido.MetaMessage('set_tempo',tempo=mido.bpm2tempo(112)))]
for t,b in tempo: msgs.append((t,-1,mido.MetaMessage('set_tempo',tempo=mido.bpm2tempo(b))))
for ch,pr,vol,pan in I.values():
    msgs.append((0,-1,mido.Message('program_change',channel=ch,program=pr)))
    for cc,v in ((7,vol),(10,pan),(91,58),(93,8)): msgs.append((0,-1,mido.Message('control_change',channel=ch,control=cc,value=v)))
for t,on,ch,p,v in ev: msgs.append((t,on,mido.Message('note_on' if on else 'note_off',channel=ch,note=p,velocity=v)))
msgs.sort(key=lambda m:(m[0],m[1])); last=0
for t,_,m in msgs:
    k=int(round(t*TPB)); m.time=k-last; last=k; tr.append(m)
tr.append(mido.MetaMessage('end_of_track',time=int((END-last/TPB)*TPB) if END>last/TPB else 0))
mid.save('/tmp/medley.mid'); print('%.1fs'%mid.length, max(p for *_,p,_ in ev))
