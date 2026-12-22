"""Independent verifier. Read original interleaved file directly. No solver import."""
import csv,hashlib,sys,json,pathlib,collections
P=pathlib.Path
FIELDS=['job','operation','machine','start','duration']
def sha(p): return hashlib.sha256(P(p).read_bytes()).hexdigest()
def demand(b,msg):
    if not b: raise ValueError(msg)
def original(p):
    lines=P(p).read_text().splitlines()
    n,m=map(int,lines[0].split())
    a=[list(map(int,l.split())) for l in lines[1:] if l.strip()]
    demand(len(a)==n and all(len(r)==m*2 and sorted(r[::2])==list(range(m)) and min(r[1::2])>0 for r in a),'bad instance')
    return n,m,{(j,k):(r[2*k],r[2*k+1]) for j,r in enumerate(a) for k in range(m)}
def save(p,rows):
    with open(p,'w',newline='') as f:
        w=csv.writer(f);w.writerow(FIELDS);w.writerows(rows)
def dag(n,m,ops,queues):
    arcs={k:[] for k in ops};indeg=dict.fromkeys(ops,0);start=indeg.copy()
    for chain in queues+[[(j,k) for k in range(m)] for j in range(n)]:
        for a,b in zip(chain,chain[1:]):
            arcs[a].append(b);indeg[b]+=1
    q=collections.deque(x for x in ops if not indeg[x]);out=[]
    while q:
        a=q.popleft();t,d=ops[a];out.append((*a,t,start[a],d))
        for b in arcs[a]:
            start[b]=max(start[b],start[a]+d);indeg[b]-=1
            if not indeg[b]:q.append(b)
    demand(len(out)==n*m,'cycle')
    return sorted(out)
def verify(raw,cert,claim=None,left=None):
    n,m,ops=original(raw);ts={};qs=[[] for _ in range(m)]
    with open(cert,newline='',encoding='utf-8-sig') as f:
        r=csv.reader(f);demand(next(r)==FIELDS,'header')
        for row in r:
            j,k,t,s,d=map(int,row);a=j,k
            demand(a in ops and a not in ts,'identity')
            demand(ops[a]==(t,d),'machine or duration')
            demand(s>=0,'negative')
            ts[a]=(s,s+d);qs[t].append(a)
    demand(len(ts)==n*m,'incomplete')
    for j,k in ts:
        if k:demand(ts[j,k-1][1]<=ts[j,k][0],'precedence')
    for q in qs:
        q.sort(key=ts.get)
        for a,b in zip(q,q[1:]):demand(ts[a][1]<=ts[b][0],'overlap')
    c=max(e for s,e in ts.values())
    demand(claim is None or c==int(claim),'makespan')
    rows=dag(n,m,ops,qs)
    early=max(s+d for _,_,_,s,d in rows)
    demand(early<=c,'left shift')
    z=dict(c=c,early=early,count=n*m,raw=sha(raw),cert=str(cert).replace('\\','/'),hash=sha(cert),status='OK')
    if early<c and left:
        save(left,rows);z['shift']=verify(raw,left,early)
    return z
if __name__=='__main__':
    print(json.dumps(verify(*sys.argv[1:]),ensure_ascii=False))
