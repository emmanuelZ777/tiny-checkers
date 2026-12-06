import os,sys,json,urllib.request as U
MATE=100000
LIM=24000
LASTD=0
LASTV=0
EXT=0
LMR=0
NODES=0
TT={}

def rc(i):return i>>2
def ix(r,f):return r*4+(f>>1)
def nm(i):
    r=i>>2;f=2*(i&3)+(r&1)
    return chr(97+f)+str(r+1)

SF=[[]for _ in range(32)]
SW=[[]for _ in range(32)]
SA=[[]for _ in range(32)]
JF=[[]for _ in range(32)]
JW=[[]for _ in range(32)]
JA=[[]for _ in range(32)]
for _r in range(8):
    for _f in range(_r&1,8,2):
        _i=ix(_r,_f)
        for _dr,_df in ((1,-1),(1,1),(-1,-1),(-1,1)):
            _r2,_f2=_r+_dr,_f+_df
            _r3,_f3=_r+2*_dr,_f+2*_df
            if 0<=_r2<8 and 0<=_f2<8:
                SA[_i].append((ix(_r2,_f2),_dr))
                if _dr>0:SF[_i].append((ix(_r2,_f2),_dr))
                else:SW[_i].append((ix(_r2,_f2),_dr))
            if 0<=_r3<8 and 0<=_f3<8:
                JA[_i].append((ix(_r2,_f2),ix(_r3,_f3),_dr))
                if _dr>0:JF[_i].append((ix(_r2,_f2),ix(_r3,_f3),_dr))
                else:JW[_i].append((ix(_r2,_f2),ix(_r3,_f3),_dr))

ADV=[0,0,2,4,7,11,16,0]
MT=[[0]*32 for _ in range(5)]
for _i in range(32):
    _r=rc(_i);_f=2*(_i&3)+(_r&1)
    _c=3 if(2<=_r<=5 and 2<=_f<=5)else 0
    if _f==0 or _f==7:_c-=1
    _b=0;_w=0
    if _r==0:_b=8 if _f in(2,6)else(4 if _f==4 else 0)
    if _r==7:_w=8 if _f in(2,6)else(4 if _f==4 else 0)
    _k=3*min(_f,7-_f)+3*min(_r,7-_r)-6
    MT[3][_i]=100+ADV[_r]+_c+_b
    MT[4][_i]=130+_k
    MT[1][_i]=-(100+ADV[7-_r]+_c+_w)
    MT[0][_i]=-(130+_k)


EV_KING = 130
EV_BACK = 8


def set_eval(adv6=None, king=None, back=None):
    global EV_KING, EV_BACK
    if king is not None:
        EV_KING = king
    if back is not None:
        EV_BACK = back
    a = list(ADV)
    if adv6 is not None:
        a[6] = adv6
    for i in range(32):
        r = rc(i); f = 2 * (i & 3) + (r & 1)
        c = 3 if (2 <= r <= 5 and 2 <= f <= 5) else 0
        if f == 0 or f == 7:
            c -= 1
        b = 0; w = 0
        if r == 0:
            b = EV_BACK if f in (2, 6) else (EV_BACK // 2 if f == 4 else 0)
        if r == 7:
            w = EV_BACK if f in (2, 6) else (EV_BACK // 2 if f == 4 else 0)
        k = 3 * min(f, 7 - f) + 3 * min(r, 7 - r) - 6
        MT[3][i] = 100 + a[r] + c + b
        MT[4][i] = EV_KING + k
        MT[1][i] = -(100 + a[7 - r] + c + w)
        MT[0][i] = -(EV_KING + k)


KG={"b":1,"B":2,"w":-1,"W":-2}
def board_of(s):
    return [KG.get(c,0) for c in s.split()[0]]


def jm(b,i,o,l,s,p,c,ap):
    e=b[o];pc=b[i]
    b[o]=0;b[l]=pc;b[i]=0
    g=0
    if not (pc*s==1 and rc(l)==(7 if s>0 else 0)):
        for o2,l2,dr in (JA[l] if pc*s>1 else (JF[l] if s>0 else JW[l])):
            if b[o2]*s<0 and not b[l2]:
                if not g:
                    g=1;q=p+[l];cc=c+[o]
                jm(b,l,o2,l2,s,q,cc,ap)
    if not g:ap((p+[l],c+[o]))
    b[i]=pc;b[l]=0;b[o]=e


def gen(b,s):
    out=[];ap=out.append
    if s>0:
        for i,v in enumerate(b):
            if v>0:
                if v>1:
                    for o,l,dr in JA[i]:
                        if b[o]<0 and not b[l]:jm(b,i,o,l,s,[i],[],ap)
                else:
                    for o,l,dr in JF[i]:
                        if b[o]<0 and not b[l]:jm(b,i,o,l,s,[i],[],ap)
    else:
        for i,v in enumerate(b):
            if v<0:
                if v<-1:
                    for o,l,dr in JA[i]:
                        if b[o]>0 and not b[l]:jm(b,i,o,l,s,[i],[],ap)
                else:
                    for o,l,dr in JW[i]:
                        if b[o]>0 and not b[l]:jm(b,i,o,l,s,[i],[],ap)
    if out:return out
    if s>0:
        for i,v in enumerate(b):
            if v>0:
                if v>1:
                    for j,dr in SA[i]:
                        if not b[j]:ap(([i,j],[]))
                else:
                    for j,dr in SF[i]:
                        if not b[j]:ap(([i,j],[]))
    else:
        for i,v in enumerate(b):
            if v<0:
                if v<-1:
                    for j,dr in SA[i]:
                        if not b[j]:ap(([i,j],[]))
                else:
                    for j,dr in SW[i]:
                        if not b[j]:ap(([i,j],[]))
    return out


def mv(b,p,c,s):
    n=b[:];f=p[0];v=n[f];n[f]=0
    for i in c:n[i]=0
    l=p[-1]
    if v==s and rc(l)==(7 if s>0 else 0):v=2*s
    n[l]=v
    return n


def ev(b,s):
    x=0;m=MT
    for i,v in enumerate(b):x+=m[v+2][i]
    return x*s


class Stop(Exception):pass


def ne(b,s,d,a,bt,nc):
    global NODES
    if nc>39:return 0
    NODES+=1
    if NODES>LIM:raise Stop
    ms=gen(b,s)
    if not ms:return -MATE+d
    if d<1 and not ms[0][1]:return ev(b,s)
    if EXT and len(ms)==1:d+=1
    k=(tuple(b),s,nc)
    e=TT.get(k)
    bm=None;a0=a
    if e and e[3]>=d:
        v,fl,bm=e[0],e[1],e[2]
        if fl==0:return v
        if fl==1:
            if v>=bt:return v
            if v>a:a=v
        else:
            if v<=a:return v
            if v<bt:bt=v
    if bm is not None and len(ms)>1:
        for z in range(len(ms)):
            if ms[z][0]==bm:
                if z:ms[0],ms[z]=ms[z],ms[0]
                break
    al=a;fst=1;z=0;nr=len(ms)
    for p,c in ms:
        nb=mv(b,p,c,s)
        q=0 if c else nc+1
        if fst:
            v=-ne(nb,-s,d-1,-bt,-al,q);fst=0
        elif LMR and not c and nr>4 and d>2 and z>2:
            v=-ne(nb,-s,d-2,-al-1,-al,q)
            if v>al:
                v=-ne(nb,-s,d-1,-al-1,-al,q)
                if al<v<bt:v=-ne(nb,-s,d-1,-bt,-al,q)
        else:
            v=-ne(nb,-s,d-1,-al-1,-al,q)
            if al<v<bt:v=-ne(nb,-s,d-1,-bt,-al,q)
        z+=1
        if v>al:
            al=v
            if v>a:bm=p
            if al>=bt:break
    if al>=bt:TT[k]=(al,1,bm,d)
    elif al<=a0:TT[k]=(al,2,bm,d)
    else:TT[k]=(al,0,bm,d)
    return al


def choose(b,s,nc=0):
    global NODES,LASTD,LASTV
    ms=gen(b,s)
    if not ms:return None
    best=ms[0]
    if len(ms)==1:return best
    TT.clear();NODES=0
    INF=MATE*2
    for d in range(1,40):
        al=-INF;bd=None;fst=1
        try:
            for p,c in ms:
                nb=mv(b,p,c,s)
                q=0 if c else nc+1
                if fst:
                    v=-ne(nb,-s,d-1,-INF,-al,q);fst=0
                else:
                    v=-ne(nb,-s,d-1,-al-1,-al,q)
                    if v>al:v=-ne(nb,-s,d-1,-INF,-al,q)
                if v>al:al=v;bd=(p,c)
        except Stop:
            return best
        if bd:best=bd;ms.remove(bd);ms.insert(0,bd)
        LASTD=d;LASTV=al
        if al>=MATE-200:break
    return best


B=""
def post(p,d):
    q=U.Request(B+p,json.dumps(d).encode(),{"Content-Type":"application/json"})
    return json.load(U.urlopen(q,timeout=30))


def main():
    global B
    B=os.environ["MAKEFUN_ENV_URL"]
    ck=os.environ.get("CHK")
    g=post("/game",{});ov=0
    while g.get("status")!="done":
        if g.get("status")=="your_move":
            pos=g["position"];b=board_of(pos);p=pos.split()
            s=1 if p[1]=="b" else -1
            if ck:
                mine=sorted("".join(nm(i) for i in x[0]) for x in gen(b,s))
                lg=sorted(g.get("legal_moves") or [])
                if mine!=lg:print("MISMATCH",pos,mine,lg,file=sys.stderr)
            m=choose(b,s,int(p[2]))
            if m is None:
                g=post("/resign",{"game":g["game"]});continue
            g=post("/move",{"game":g["game"],"move":"".join(nm(i) for i in m[0])})
        else:
            ov+=1
            if ov>60:break
            g=post("/game",{})


if __name__=="__main__":
    main()
