"""Brute-force checks with no benchmark downloads."""
import itertools as it,random
import cached,wcheck
from verify import demand
def reject(f):
    try:f()
    except ValueError:return
    raise AssertionError('invalid proof accepted')
def single():
    rng=random.Random(12713);feasible=0;count=0
    for n in range(2,7):
        seq=list(range(n))
        perms=list(it.permutations(seq))
        for _ in range(120):
            p=[rng.randint(1,7) for i in seq];r=[rng.randrange(13) for i in seq];q=[rng.randrange(13) for i in seq]
            P=[set(i for i in range(j) if rng.randrange(8)==0) for j in seq]
            H=sum(p)+rng.randint(0,14)
            allok=[]
            for a in perms:
                done=set();clock=0;beg=[0]*n
                for x in a:
                    if not P[x]<=done:break
                    beg[x]=max(clock,r[x]);clock=beg[x]+p[x]
                    if clock+q[x]>H:break
                    done.add(x)
                else:
                    tail=[0]*n;end=H
                    for x in reversed(a):
                        tail[x]=max(H-end,q[x]);end=H-tail[x]-p[x]
                    allok.append((a,beg,tail))
            for cls in [wcheck.Instance,cached.Cached]:
                obj=cls((n,1,p,[seq]),2,H,1)
                A=r[:];B=q[:];pred=[s.copy() for s in P]
                ok=obj.machine(0,A,B,pred)
                demand(ok or not allok,'false exclusion')
                for a,beg,tail in allok:
                    for j,v in enumerate(a):
                        demand(A[v]<=beg[v] and B[v]<=tail[v] and pred[v]<=set(a[:j]),'invalid bound')
            feasible+=bool(allok);count+=1
    print('machine windows',count,'with feasible orders',feasible)
def tiny():
    # Job 0 uses 0 then 1, job 1 uses 1 then 0. Optimum is 7.
    data=(2,2,[3,3,4,3],[[0,3],[2,1]])
    for cls in [wcheck.Instance,cached.Cached]:
        for mask in range(4):
            cls(data,2,6,mask).prove({})
            obj=cls(data,2,7,mask);demand(obj.consistent(obj.state),'positive')
            reject(lambda:cls(data,2,7,mask).prove({}))
            reject(lambda:cls(data,2,7,mask).prove({'failed':[[0,0,1]]}))
            reject(lambda:cls(data,2,7,mask).prove({'split':[0,0,1],'children':[{}]}))
    print('positive, negative and damaged proof controls passed')
if __name__=='__main__':tiny();single()
