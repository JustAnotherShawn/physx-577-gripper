"""Controls for relative motion reconstruction. Assisted by Codex"""
from motion import *
assert __debug__
def main():
    _,_,_,h=parse(read('rot')[0][0,0])
    ident=(0,0,0,1);theta=math.pi/4
    p={'plate':(.007,0,.25,0,-math.sin(theta),0,math.cos(theta)),
       'left':(-.005,0,.13503,*ident),'right':(.005,0,.13503,*ident)}
    d=gaps(p,h)[0]
    assert max(map(abs,d.values()))<.001
    def move(q,x):return (q[0]+x,*q[1:])
    translated={k:move(v,.1)for k,v in p.items()}
    moved=gaps(translated,h)[0]
    assert all(abs(moved[k]-v)<1e-8 for k,v in d.items())
    shifted=gaps(dict(p,plate=move(p['plate'],1e-6)),h)[0]
    assert all(abs(shifted[k]-v-(1 if k.startswith('L')else -1))<1e-8 for k,v in d.items())
    compressed=gaps(dict(p,left=move(p['left'],1e-6),right=move(p['right'],-1e-6)),h)[0]
    assert all(abs(compressed[k]-v+1)<1e-8 for k,v in d.items())
    tilt=1e-4
    b=dict(p,plate=(.007,0,.25,0,-math.sin(theta-tilt/2),0,math.cos(theta-tilt/2)))
    z=gaps(b,h)
    assert abs(z[2]-100)<1e-7
    assert abs(abs(z[0]['Lmb']-z[0]['Lmt'])-4.093)<1e-5
    samples={i:z for i in range(8)}
    assert motion(samples,0,7)==0
    samples[3]=(shifted,0.,0.)
    assert motion(samples,0,7)>1 and samples[0]==samples[7]
    print('Passed common translation, plate translation, squeeze, tilt, stationary support and intermediate excursion tests.')
if __name__=='__main__':main()
