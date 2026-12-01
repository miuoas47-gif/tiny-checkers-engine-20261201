import json,os,sys,urllib.request,urllib.error
U=os.environ.get("MAKEFUN_ENV_URL") or sys.exit("no env")
F="abcdefgh"
C={".":0,"b":1,"B":2,"w":3,"W":4}
ST=[[] for _ in range(32)]
JP=[[] for _ in range(32)]
for i in range(32):
 r=i//4;f=(i%4)*2+r%2
 for dr,df in ((-1,-1),(-1,1),(1,-1),(1,1)):
  r2,f2=r+dr,f+df
  if 0<=r2<8 and 0<=f2<8:
   j=r2*4+(f2-r2%2)//2;ST[i].append((j,dr))
   r3,f3=r+2*dr,f+2*df
   if 0<=r3<8 and 0<=f3<8:
    JP[i].append((j,r3*4+(f3-r3%2)//2,dr))
P=[[0]*32 for _ in range(5)]
for i in range(32):
 r=i//4;f=(i%4)*2+r%2;c=4 if f in (3,4) else 2 if f in (2,5) else 0
 P[1][i]=100+r*6+c+(5 if r==0 else 0)
 P[3][i]=100+(7-r)*6+c+(5 if r==7 else 0)
 P[2][i]=175+c;P[4][i]=175+c
N=[0];BUD=25000;TT={}
class Out(Exception):pass
def ev(b,s):
 t=0
 for i,p in enumerate(b):
  if p:t+=P[p][i] if p<3 else -P[p][i]
 return t if s==0 else -t
def jump(b,i,p,path,caps,out,s):
 fw=1 if s==0 else -1;fd=False
 for m,l,dr in JP[i]:
  q=b[m]
  if q and (q<3)!=(s==0) and not b[l] and (p%2==0 or dr==fw):
   fd=True;b[i]=0;b[m]=0;b[l]=p
   if p%2 and l//4==(7 if s==0 else 0):out.append((tuple(path+[l]),tuple(caps+[m])))
   else:jump(b,l,p,path+[l],caps+[m],out,s)
   b[i]=p;b[m]=q;b[l]=0
 if not fd and caps:out.append((tuple(path),tuple(caps)))
def gen(b,s):
 caps=[]
 for i,p in enumerate(b):
  if p and (p<3)==(s==0):jump(b,i,p,[i],[],caps,s)
 if caps:return caps
 ms=[];fw=1 if s==0 else -1
 for i,p in enumerate(b):
  if p and (p<3)==(s==0):
   for t,dr in ST[i]:
    if not b[t] and (p%2==0 or dr==fw):ms.append(((i,t),()))
 return ms
def apply(b,mv,s):
 path,caps=mv;nb=b[:];p=nb[path[0]];nb[path[0]]=0
 for c in caps:nb[c]=0
 if p%2 and path[-1]//4==(7 if s==0 else 0):p+=1
 nb[path[-1]]=p;return nb
def q(b,s,a,be,qd,ply):
 N[0]+=1
 if N[0]>BUD:raise Out
 ms=gen(b,s)
 if not ms:return -10000+ply
 if not ms[0][1] or qd<=0:return ev(b,s)
 for mv in ms:
  v=-q(apply(b,mv,s),1-s,-be,-a,qd-1,ply+1)
  if v>=be:return be
  if v>a:a=v
 return a
def neg(b,s,d,a,be,ply):
 N[0]+=1
 if N[0]>BUD:raise Out
 if d<=0:return q(b,s,a,be,10,ply)
 k=bytes(b)+bytes([s]);e=TT.get(k)
 if e and e[0]>=d:
  if e[2]==0:return e[1]
  if e[2]==1 and e[1]>=be:return e[1]
  if e[2]==2 and e[1]<=a:return e[1]
 ms=gen(b,s)
 if not ms:return -10000+ply
 ms.sort(key=lambda m:(-len(m[1]),-(m[0][-1]//4) if s==0 else m[0][-1]//4))
 if e and e[3] in ms:ms.remove(e[3]);ms.insert(0,e[3])
 bs=-10**9;bm=ms[0];a0=a
 for mv in ms:
  v=-neg(apply(b,mv,s),1-s,d-1,-be,-a,ply+1)
  if v>bs:bs=v;bm=mv
  if v>a:a=v
  if a>=be:break
 TT[k]=(d,bs,1 if a>=be else 2 if bs<=a0 else 0,bm)
 return bs
def think(b,s):
 ms=gen(b,s)
 if len(ms)==1:return ms[0]
 N[0]=0;TT.clear()
 best=max(ms,key=lambda m:(len(m[1]),ev(apply(b,m,s),s)))
 try:
  for d in range(2,10):
   bv=-10**9;bm=best;a=-10**9
   ms.remove(best);ms.insert(0,best)
   for mv in ms:
    v=-neg(apply(b,mv,s),1-s,d-1,-10**9,-a,1)
    if v>bv:bv=v;bm=mv
    if v>a:a=v
   best=bm
 except Out:pass
 return best
def nm(i):return F[(i%4)*2+(i//4)%2]+str(i//4+1)
def post(p,body):
 q=urllib.request.Request(U+p,data=json.dumps(body).encode(),headers={"content-type":"application/json"})
 try:
  with urllib.request.urlopen(q) as r:return json.load(r)
 except urllib.error.HTTPError as e:sys.exit(f"{p}: HTTP {e.code} {e.read().decode(errors='replace')}")
while True:
 g=post("/game",{})
 if g["status"]=="done":break
 while g["status"]=="your_move":
  z=g["position"].split();b=[C[c] for c in z[0]];s=0 if z[1]=="b" else 1
  m="".join(nm(i) for i in think(b,s)[0])
  if m not in g["legal_moves"]:m=g["legal_moves"][0]
  g=post("/move",{"game":g["game"],"move":m})
 print(f"game {g['game']}: {g['outcome']} by {g['reason']}",file=sys.stderr)
print(f"done: {g.get('wins')} won, {g.get('draws')} drawn, {g.get('losses')} lost",file=sys.stderr)
