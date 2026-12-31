"""Offline checks on the supplied measurements and physical references. Assisted by Codex."""
import csv, math, struct
from pathlib import Path

if not __debug__:
    raise SystemExit('Run without -O to enable numerical checks')

def read(study):
    with Path(__file__).with_name(study + '.csv').open() as f:
        return list(csv.DictReader(f))

def f32(x):
    return struct.unpack('f',struct.pack('f',x))[0]

def close(x,y,tol=1e-9):
    assert abs(x-float(y))<tol,(x,y)

U=.00762939453125
H=f32(.0000625)
m=2*f32(.0265)
S=read('STOCK041')
assert len({(r['mode'],r['gpu'],r['id']) for r in S})==len(S)==360
for mode in ('run','brake','half','twice','one','zero'):
    for gpu in '01':
        group=[r for r in S if r['mode']==mode and r['gpu']==gpu]
        assert len(group)==30
        early=reverse=short=0
        real=[]
        worst=0.
        for r in group:
            M=float(r['mass_g'])*.001
            d=int(r['offset'])
            j=float(r['first_J'])
            j0=1e6*U*M*m/(M+m)
            P,V=int(r['P']),int(r['V'])
            if d<0:
                assert j>0
                real.append(j/j0)
                continue
            g=(512+d)*2**-30-U*H
            assert g>0 and float(r['first_gap_nm'])>0
            ratio=max(0,1-g*P/(U*H))*(1-(M/(m+2*M))**V)
            close(ratio,j/j0,7.2e-6)
            early+=int(j>.1)
            if mode=='run':
                deficit=j0-j-float(r['second_J'])
                short+=int(deficit>.1)
                worst=max(worst,abs(deficit))
            else:
                assert float(r['brake_free_min_nm'])>0
                reverse+=int(float(r['plate_mm_s'])*(1 if r['side']=='R' else -1)<0)
        assert len(real)==6 and early=={'run':18,'brake':18,'half':24,'twice':6,'one':18,'zero':0}[mode]
        if mode=='run':
            assert short==(6 if gpu=='0' else 0)
            assert worst<(.00034 if gpu=='1' else 24.316)
        if mode=='brake':assert reverse==18
        if mode=='zero':assert min(real)>.269 and max(real)<.334
        print(mode,('CPU','GPU')[int(gpu)],'early',early,'reversed',reverse,
              'minimum due share',round(min(real),6),'unbraked shortfalls',short if mode=='run' else '-')

# Readback mass uses binary32 reciprocal twice. Recalculate from the measured entry.
M=f32(1/f32(1/f32(.106)))
pulse=read('PULSE042')
assert len(pulse)==16
for r in pulse:
    F=abs(float(r['force_N']))
    g=float(r['entry_nm'])*1e-9
    w=abs(float(r['input_u_mm_s']))*.001-float(r['input_v_mm_s'])*.001
    assert float(r['already_uNs'])==float(r['actual_pulse_uNs'])==0
    assert abs(float(r['coast_uNs']))<.000016
    D=w*w-2*F*g/M
    if F==100:
        assert D<0 and float(r['jaw_W_uNs'])==0
    else:
        assert F==25 and D>0
        t=2*g/(w+math.sqrt(D))*1e6
        close(t,r['from_entry_us'])
        close(m*M/(m+M)*math.sqrt(D)*1e6,r['read_mass_J_uNs'])
        assert t<float(r['dt_us']) and float(r['force_floor_N'])>34.32
        assert float(r['J_velocity_cap_uNs'])<.0000201<32.043<float(r['W_world_min_uNs'])
        assert float(r['W_q_min_uNs'])>33.569 and float(r['J_floor_uNs'])>140.488
print('Eight unavoidable strikes and eight clear controls verified from measured pulse entries')

B=read('BRAKE040')
assert len(B)==24 and sum(float(r['J'])>0 for r in B)==18
for r in B:
    assert float(r['W'])==float(r['J63'])==0
    if float(r['J'])>0:assert r['phase']=='V' and r['first']=='64'
    close(-float(r['V64_gap_nm'])*1e-6/(H/64),r['V64_bias_mm_s'],2e-6)
T=read('TRACE044')
assert len(T)==8
for r in T:
    assert float(r['P63_uNs'])==float(r['J_uNs'])==float(r['reported_J_uNs'])==0
    if r['mode']=='light':
        assert float(r['peak_uNs'])>float(r['W_uNs'])>0
        assert int(r['first'])<int(r['peak_visit'])<int(r['final_zero'])<=63
    else:assert float(r['peak_uNs'])==0
assert {r['mode']:int(r['shortfalls']) for r in read('MOTION043')}=={'off':6,'pose':10,'motion':0,'both':0}

# Analytical controls use exact nominal SI parameters, unlike the encoded stock inputs.
M,m,g=.106,.053,64*2**-30
mu=M*m/(M+m)
for r in read('Finite035'):
    F=float(r['brake_N'])
    c=U*math.sqrt(max(0,1-F/51.7578125))
    close(mu*c*1e6,r['right_uNs'])
    if F<=51.7578125:
        t=2*g/(U+c)
        close(t*1e6,r['touch_us'])
        close(mu*c*(1-t/.001)*1e6,r['right_W_uNs'])
    else:assert r['touch_us']==''
T=M*U/25
for r in read('Support036'):
    a=25/M-float(r['closing_N'])/m
    c=math.sqrt(U**2-2*a*g)
    rem=T-2*g/(U+c)
    I=mu*c
    S=mu*max(0,-a)*rem
    close((I+S)*1e6,r['J_uNs'])
    close((I+S/2)*rem/T*1e6,r['W_uNs'])
    close(max(0,a)*rem**2*.5e9,r['right_end_nm'])
for r in read('release044'):
    if r['rule']=='guarded':
        assert max(float(r[k]) for k in ('abs_err_J','abs_err_W','abs_err_gap'))<1e-8
    if r['rule']=='impact_floor':
        assert float(r['abs_err_gap'])>2.725
print('Diagnostic rows, analytical controls and reduced-model summaries checked')
