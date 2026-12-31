"""Best-case geometric lower bounds at fixed contact locations from the 5 µs replay."""
from pathlib import Path
from itertools import combinations
import csv,sys,math
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base.parent/'entry'))
from crossing import axes,points,sub,dot,mul,unit,cross,load_shapes,adv,spacing
def rows(f):
    with (base.parent/f).open() as src:return list(csv.DictReader(src))
def mat_solve(A,y):
    a=[list(r)+[v] for r,v in zip(A,y)]
    for j in range(len(a)):
        k=max(range(j,len(a)),key=lambda i:abs(a[i][j]))
        if abs(a[k][j])<1e-12:return None
        a[j],a[k]=a[k],a[j]
        a[j]=[q/a[j][j] for q in a[j]]
        for i in range(len(a)):
            if i!=j:a[i]=[u-a[i][j]*v for u,v in zip(a[i],a[j])]
    return [r[-1] for r in a]
def minimum(C,W):
    # Minimise x' W x/2 under a.x >= b via KKT active sets.
    for n in range(len(W)+1):
        for act in combinations(C,n):
            D=[tuple(q/w for q,w in zip(a,W)) for a,b in act]
            coeff=mat_solve([[dot(a,d) for d in D] for a,b in act],[b for a,b in act])
            if coeff is None or min(coeff,default=0)<-1e-8:continue
            x=tuple(sum(z*d[j] for z,d in zip(coeff,D)) for j in range(len(W)))
            if min(dot(a,x)-b for a,b in C)>=-1e-8:return x
    raise ValueError('infeasible')
def study():
    out=[]
    f=base.parent/'entry/logs/stick-0/original_10-1.log'
    poses,hulls,m=load_shapes(f)
    logs=rows('data/device_P.csv')
    assert m[7:]==(0.,0.,0.,1.)
    for frame in (19,20):
        p=poses['plate',frame-1]
        c=points(p,[m[4:7]])[0]
        U=axes(p)
        def body(v):return tuple(dot(v,u) for u in U)
        def world(v):return tuple(dot(v,col) for col in zip(*U))
        contacts={}
        for r in logs:
            if int(r['mode'])!=0 or int(r['frame'])!=frame:continue
            vec=lambda k:tuple(float(r[k+'.'+i]) for i in 'xyz')
            z=vec('normal'); side='L' if z[0]<0 else 'R'
            axis=unit(mul(z,-1 if side=='L' else 1))
            if contacts:assert math.dist(axis,N)<1e-10
            N=axis;dt=float(r['totalDt']);gap=float(r['separation'])
            assert (gap<0)==(side=='L') and abs(dt-5e-6)<1e-12
            arm=body(cross(sub(vec('point'),c),N))
            contacts[side+str(int(float(r['j'])))]=(arm,gap)
        assert set(contacts)=={'L0','L1','R0','R1'}
        for rule in ('main','both','exact','closed','sat'):
            for target in [3.0]:
                jaw=.1*N[0]
                activeR=['R1'] if rule=='main' else ['R1','R0']
                L=[(contacts[key][0],target-jaw) for key in ['L0','L1']]
                R=[]
                for key in activeR:
                    arm,gap=contacts[key]
                    if key=='R1' and rule=='sat':gap=spacing(p,poses['right',frame-1],hulls['plate'],hulls['right'])[0]*.001
                    if rule=='closed':gap=0.
                    R.append((arm,jaw+gap/dt))
                angular=minimum([(sub(a,b),lo-hi) for a,lo in L for b,hi in R],(1.,1.,1.))
                lo=max(h-dot(a,angular) for a,h in L);hi=min(h-dot(a,angular) for a,h in R)
                assert lo<=hi+1e-8
                energy=minimum([((1.,)+a,h) for a,h in L]+[((-1.,)+mul(a,-1),-h) for a,h in (R+L if rule=='exact' else R)],m[:4])
                for metric,x in [('min_spin',(max(lo,min(hi,0)),)+angular),('min_energy',energy)]:
                    v=x[0];w=world(x[1:])
                    rates={k:(1 if k[0]=='L' else -1)*(v+dot(a,x[1:]))+jaw for k,(a,g) in contacts.items()}
                    K=.5*sum(q*q*h for q,h in zip(x,m[:4]))
                    row=dict(frame=frame,rule=rule,metric=metric,target_m_s=target,jaw_normal_m_s=jaw,duration_us=dt*1e6,
                         spin_rad_s=math.hypot(*w),energy_J=K,v_normal_m_s=v,wx=w[0],wy=w[1],wz=w[2],**rates)
                    if rule=='exact':assert max(abs(rates[k]-target) for k in ('L0','L1'))<1e-7
                    # Hold velocities constant for a full call and independently advance both hulls.
                    plate=adv(p[:7]+mul(N,v)+w,m[4:7],dt)
                    for side,s in [('left',-1),('right',1)]:
                        q=poses[side,frame-1]
                        q2=adv(q[:7]+(s*.1,0.,0.,0.,0.,0.),(0.,0.,0.),dt)
                        row[side+'_start_um']=1000*spacing(p,q,hulls['plate'],hulls[side])[0]
                        row[side+'_end_um']=1000*spacing(plate,q2,hulls['plate'],hulls[side])[0]
                    out.append(row)
    return out
if __name__=='__main__':
    out=study()
    write=csv.DictWriter(sys.stdout,fieldnames=list(out[0]),lineterminator='\n');write.writeheader();write.writerows(out)
