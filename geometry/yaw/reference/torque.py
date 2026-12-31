"""Reconstruct the pre-step velocity field at each reported world point.
Normals are printed towards the jaw. Locations are rounded in the post-step actor frame.
"""
from check import *
def add(a,b):return tuple(i+j for i,j in zip(a,b))
def masscenter(p,m):return world(p,axes(p),m[4:7])
def velocity(p,arm):return add(p[7:10],cross(p[10:],arm))
def angular(p,m):return tuple(sum(m[k+1]*u[j]*dot(u,p[10:]) for k,u in enumerate(axes(p))) for j in range(3))
def notes(build):
    out=[]
    for test in (8,9,14,15):
        lines,s,shape,m,iv,imp,state=decode(folder(build,test)/'original_10-1.log')
        for n in (0,1,2,3,4,5):
            p=s[n-1]['plate'];q=s[n]['plate']
            com=masscenter(p,m['plate']);c2=masscenter(q,m['plate'])
            if n==0:base=com
            dlz=sub(angular(q,m['plate']),angular(p,m['plate']))[2]
            active=[];tot={'L':0.,'R':0.}
            for l in lines:
                if not l.startswith(f'CONTACT frame={n} '):continue
                def vec(name):return tuple(map(float,l.split(name+'=(')[1].split(')')[0].split(',')))
                norm=vec('normal')
                side='L' if norm[0]<0 else 'R'
                jaw='link7' if side=='L' else 'link8'
                a=s[n-1][jaw]
                pos=world(q,axes(q),vec('local'))
                arm=sub(pos,com)
                rel=sub(velocity(p,arm),velocity(a,sub(pos,masscenter(a,m[jaw]))))
                opening=-dot(norm,rel)
                impulse=vec('impulse')
                if math.hypot(*impulse)<=1e-7:continue
                torque=-cross(arm,impulse)[2]
                active.append(opening);tot[side]+=torque
            out.append(dict(build=build,mode=test,n=n,end_us=sum(iv[n][1:]),active_points=len(active),opening_min_mps=min(active,default=''),opening_max_mps=max(active,default=''),spin_z=q[12],measured_dLz=dlz,estimated_left=tot['L'],estimated_right=tot['R'],residual=dlz-sum(tot.values()),com_offset_um=1e6*math.dist(c2,base)))
    save(here/f'{build}-torque.csv',out)
    return out
if __name__=='__main__':notes(sys.argv[1] if len(sys.argv)>1 else 'v5')
