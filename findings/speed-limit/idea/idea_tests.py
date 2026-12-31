import tgs_idea as m, math, sys
DRIVE=(400.0,80.0,100.0)
VAR=(('V5',dict()),('V5 + limit as total',dict(limit_total=True)),('V5 + limit as total + withdraw',dict(limit_total=True,withdraw=True)),('withdraw only',dict(withdraw=True)),('cand 3',dict(candidate=3)))
def make(gap_um, qd7=0.0):
    S=m.State(p=(0.0,0.0,0.25),q7=0.010,qd7=qd7); g=S.gaps()[0]
    return m.State(p=(-(g-gap_um*1e-6),0.0,0.25),q7=0.010,qd7=qd7)
def run(mk,dts,**kw):
    S=mk(); rows=m.run(S,dts,**kw); E=[r[6] for r in rows]
    return dict(pk=max(E)*1e3,step=E.index(max(E))-1,E1=rows[1][6]*1e3,L1=rows[1][2],R1=rows[1][3],end=E[-1]*1e3,spin=max(r[8] for r in rows),gL=rows[-1][4]*1e3,gR=rows[-1][5]*1e3,jaw=-S.qd7,rows=rows)
def show(label,mk,dts,**kw):
    print(label); out={}
    for name,v in VAR:
        r=run(mk,dts,**dict(kw,**v)); out[name]=r
        print('   %-31s peak %10.4f mJ (call %3d) first call %10.4f mJ L %.4f R %.4f  end %9.4f mJ  spin %7.3f  end gaps %+9.2f/%+9.2f um  jaw %+.3f'%(name,r['pk'],r['step'],r['E1'],r['L1'],r['R1'],r['end'],r['spin'],r['gL'],r['gR'],r['jaw']))
    return out
def r137(): return m.State(p=(0.0046387,0.0003354,0.2503790),q=(0.013717,-0.704759,0.014546,0.709165),v=(0.52349,0.07494,0.05994),w=(-0.3403,-15.6683,8.4478),q7=0.0060062,q8=-0.0060110,qd7=-0.12868)
def r835(): return m.State(p=(0.00530441478,0.000463121512,0.250567108),q=(0.0155803338,-0.710441947,0.0163398273,0.703393459),v=(0.54786551,-0.103724219,0.00281271338),w=(1.39437938,-3.4074111,-22.3526421),q7=0.00609123148,qd7=-0.111262351)
def schedule(window):
    dts=[]; t=0
    while len(dts)<500:
        us=window if 750<=t<1000 else (250 if t<12000 else 4000)
        dts.append(us*1e-6); t+=us
    return dts
if __name__=='__main__':
    print('Gripper model (four points per pad, plate free in 3-D, two jaws with a mimic). Plate energy in mJ. Model only.')
    G=(-2,-5,-10,-15,-30,-100,-500)
    for qd,lab in ((0.0,'jaws at rest'),(-0.1,'jaws closing at 0.1 m/s')):
        print('one call, %s; overlap um: '%lab+' '.join('%g'%-g for g in G))
        for dt in (4e-3,250e-6,100e-6,5e-6):
            for name,v in VAR:
                row=[]
                for g in G:
                    S=make(g,qd); m.step(S,dt,**v); row.append(S.energy()*1e3)
                print('   dt %5.0f us %-31s'%(dt*1e6,name)+''.join('%10.4f'%e for e in row))
    show('slow mode 2: one side 0.5 mm, 500 calls of 100 us',lambda: m.State(p=(0.0055,0.0,0.25),q7=0.006),[1e-4]*500)
    show('slow mode 7: plate at -0.5 m/s into the overlapped pad',lambda: m.State(p=(0.0055,0.0,0.25),v=(-0.5,0.0,0.0),q7=0.006),[1e-4]*500)
    show('slow mode 8: both sides 0.5 mm',lambda: m.State(p=(0.007,0.0,0.25),q7=0.0045),[1e-4]*500)
    show('slow mode 9: the same with +1e-7 m/s',lambda: m.State(p=(0.007,0.0,0.25),v=(1e-7,0.0,0.0),q7=0.0045),[1e-4]*500)
    show('2 mm on both sides at 4 ms',lambda: m.State(p=(0.0055,0.0,0.25),q7=0.0045),[4e-3]*50)
    show('restart 137, window 250 (starts with %.1f mJ), drive'%(r137().energy()*1e3),r137,schedule(250),drive=DRIVE)
    show('restart 835, 5 us calls (starts with %.1f mJ), drive'%(r835().energy()*1e3),r835,[5e-6]*200,drive=DRIVE)
    show('centred closing from clear space, 4 ms, drive',lambda: m.State(p=(0.007,0.0,0.25),q7=0.0075,qd7=-0.1),[4e-3]*100,drive=DRIVE)
    o=show('off-centre closing, 4 ms, drive',lambda: m.State(p=(0.0060,0.0,0.25),q7=0.0075,qd7=-0.1),[4e-3]*100,drive=DRIVE)
    for name,_ in VAR[1:]:
        a=o['V5']['rows']; b=o[name]['rows']
        print('      %-31s against V5: largest energy difference %.5f mJ, largest gap difference %.3f um'%(name,max(abs(x[6]-y[6]) for x,y in zip(a,b))*1e3,max(max(abs(x[4]-y[4]),abs(x[5]-y[5])) for x,y in zip(a,b))*1e3))
    o=show('resting squeeze under drive, 4 ms',lambda: m.State(p=(0.007,0.0,0.25),q7=0.005),[4e-3]*100,drive=DRIVE)
    for name,_ in VAR[1:]:
        a=o['V5']['rows']; b=o[name]['rows']
        print('      %-31s against V5: largest energy difference %.5f mJ, largest gap difference %.3f um'%(name,max(abs(x[6]-y[6]) for x,y in zip(a,b))*1e3,max(max(abs(x[4]-y[4]),abs(x[5]-y[5])) for x,y in zip(a,b))*1e3))
