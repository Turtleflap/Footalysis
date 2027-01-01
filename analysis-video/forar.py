import numpy as np
def ballforar(T,B,rate=5,inn=1.5,ut=2.3,zmax=1.1,minst=.5,skala=10):           # kven har ballen? [[frå, til, spor]]. Ingen når det er usikkert
    n=len(B);N=[]
    for j in range(n):
        c=[]
        if B[j] is not None and (len(B[j])<3 or B[j][2]<zmax):
            for k,t in enumerate(T):
                u=j-t["i"]
                if 0<=u<len(t["p"])//2:c.append((float(np.hypot(t["p"][2*u]/skala-B[j][0],t["p"][2*u+1]/skala-B[j][1])),k))
        N.append(sorted(c))
    H=[-1]*n;cur=-1
    for j in range(n):
        D=dict((k,d) for d,k in N[j]);best=N[j][0] if N[j] else (99,-1);two=N[j][1][0] if len(N[j])>1 else 99
        keep=cur>=0 and D.get(cur,99)<ut and D.get(cur,99)<best[0]+.9
        if keep:H[j]=cur
        else:cur=best[1] if best[0]<inn and two-best[0]>.35 else -1;H[j]=cur
    R=[];j=0
    while j<n:
        e=j
        while e+1<n and H[e+1]==H[j]:e+=1
        if H[j]>=0:R.append([j,e,H[j]])
        j=e+1
    Q=[]                                                              # slå saman korte brot hos same spelar, kast dei for korte
    for r in R:
        if Q and Q[-1][2]==r[2] and r[0]-Q[-1][1]<=3:Q[-1][1]=r[1]
        else:Q.append(r)
    return [q for q in Q if (q[1]-q[0]+1)/rate>=minst]
