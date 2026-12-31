from kernel import *
import itertools
from collections import Counter
allpass=[];allsteps=[];quality=defaultdict(float)
def check(k,x):
    assert math.isfinite(x)
    quality[k]=max(quality[k],abs(x))
def xyz(prefix,name,suffix,v):
    return {f'{prefix}_{name}_{c}_{suffix}':t for c,t in zip('xyz',v)}
def block(prefix,dp,L,dlin,drot):
    return {**xyz(prefix,'dp','Ns',dp),**xyz(prefix,'dL','Nms',L),prefix+'_dK_lin_J':dlin,prefix+'_dK_rot_J':drot,prefix+'_dK_J':dlin+drot}
def diffblocks(pfx,a,b):
    return {k.replace(a[0]+'_',pfx+'_',1):a[1][k]-b[1][k.replace(a[0]+'_',b[0]+'_',1)] for k in a[1]}
def agg(items):
    return {k:fsum(x[k] for x in items) for k in items[0]}
def outer(v,w,m,E,I,prefix='start'):
    K1=.5*m*dot(v,v); K2=.5*dot(w,T(E,I,w,1))
    return {**xyz(prefix,'v','mps',v),**xyz(prefix,'omega','rads',w),prefix+'_K_lin_J':K1,prefix+'_K_rot_J':K2,prefix+'_K_J':K1+K2}
def subKE(x,y):return .5*dot(add(x,y),sub(y,x))
def transfer(prefix,v,u,dp,du,m,E,I):
    dv=mul(dp,1/m)
    return block(prefix,dp,T(E,I,du,.5),dot(add(v,mul(dv,.5)),dp),dot(add(u,mul(du,.5)),du))
def record_actual(prefix,v,u,x,y,m,E,I):
    return block(prefix,mul(sub(x,v),m),T(E,I,sub(y,u),.5),m*subKE(v,x),subKE(u,y))
def total_block(pfx,a,b,x,y):
    return {k.replace(a+'_',pfx+'_',1):x[k]+y[k.replace(a+'_',b+'_',1)] for k in x}
def samples(mode):
    trace=extract(mode)
    assert all(trace['same'].values())
    bodies,masses=body_inputs(trace)
    m=masses['plate'][0];I=masses['plate'][1:4];C=masses['plate'][4:7]
    assert masses['plate'][7:]==(0.,0.,0.,1.)
    for frame in range(23):
        grp=trace['groups'][frame]
        prior=bodies['plate',frame-1];out=bodies['plate',frame]
        E=axes(prior);EF=axes(out);CS=add(prior[:3],rot(E,C))
        vi=prior[7:10];wi=prior[10:13];vf=out[7:10];wf=out[10:13]
        ui=T(E,I,wi,.5);uf=T(E,I,wf,.5)
        cursor_v=vi;cursor_u=ui
        parts=[];interlogs=[]
        for k,side,A,V,ns,rs,fs,ps,start,end in patches(trace,frame):
            a=vec(A,'linVel1');b=vec(A,'angVel1')
            x=vec(V,'linVel1');y=vec(V,'angVel1')
            n=vec(A,'normal')
            if not parts:
                entry=record_actual('entry',vi,ui,a,b,m,E,I)
                raw_v=a;raw_u=b
            else:
                interlogs.append(record_actual('between',cursor_v,cursor_u,a,b,m,E,I))
                check('interpatch_dv_mps',mag(sub(cursor_v,a)))
                check('interpatch_du_sqrtJ',mag(sub(cursor_u,b)))
            pN=Z;uN=Z
            imn=Z;imu=Z
            for nn,rr,pr in zip(ns,rs,ps):
                rv=col(rr,'deltaRBLin');ru=col(rr,'deltaRBAng')
                cr=cross(sub(vec(pr,'point'),CS),n)
                check('R_linear_sign_error',mag(add(mul(rv,m),n)))
                check('R_angular_sign_error',mag(add(vec(rr,'rbXn'),ru)))
                check('R_lever_world_error_m',mag(add(T(E,I,ru,.5),cr)))
                check('prep_slop',pr['slop'])
                pN=add(pN,mul(rv,m*nn['deltaF']))
                uN=add(uN,mul(ru,nn['deltaF']))
                imn=add(imn,mul(n,nn['deltaF']))
                imu=add(imu,mul(vec(rr,'rbXn'),nn['deltaF']))
            # V.imp1 is the negative of the impulse that moves the plate.
            # Tangent coordinates are not in R. Reconstruct linear tangent axes from preparation.
            assert abs(n[0])>.99
            check('prep_jaw_vrel1_within_patch_mps',max(q['vrel1']for q in ps)-min(q['vrel1']for q in ps))
            vjaw=(ps[0]['vrel1']/n[0],0.,0.)
            t0,t1=tangent(n,sub(vjaw,vi))
            c0=fsum(f['deltaF0']for f in fs); c1=fsum(f['deltaF1']for f in fs)
            pT=add(mul(t0,-c0),mul(t1,-c1))
            vimp=vec(V,'imp1.top');uimp=vec(V,'imp1.bottom')
            pTcheck=sub(imn,vimp)
            uT=sub(imu,uimp)
            check('tangent_F_vs_V_Ns',mag(sub(pT,pTcheck)))
            check('tangent_F_pair_norm_Ns',abs(mag(pTcheck)-hypot(c0,c1)))
            check('actual_deltaF_vs_F_diff_Ns',max(abs((f['newAppliedForce'+j]-f['appliedForce'+j])-f['deltaF'+j])for f in fs for j in '01'))
            check('tangent_normal_dot_Ns',abs(dot(pT,n)))
            check('angular_V_vs_contact_du_sqrtJ',mag(sub(add(uN,uT),sub(y,b))))
            check('linear_V_vs_contact_dp_Ns',mag(sub(add(pN,pT),mul(sub(x,a),m))))
            after_v=add(a,mul(pN,1/m));after_u=add(b,uN)
            normal=transfer('normal',a,b,pN,uN,m,E,I)
            friction=transfer('friction',after_v,after_u,pT,uT,m,E,I)
            total=total_block('contact','normal','friction',normal,friction)
            actual=record_actual('av',a,b,x,y,m,E,I)
            resid=diffblocks('roundoff',('av',actual),('contact',total))
            check('AV_vs_contact_dK_J',resid['roundoff_dK_J'])
            mixed_lin=dot(pN,pT)/m; mixed_rot=dot(uN,uT)
            pinfo=dict(mode=mode,frame=frame,start_us=grp['us'],end_us=grp['us']+grp['dt'],dt_us=grp['dt'])
            diagnostic=dict(n_delta_Ns=fsum(v['deltaF']for v in ns),tangent_delta_0_Ns=c0,tangent_delta_1_Ns=c1,
                tangent_F_vs_V_Ns=mag(sub(pT,pTcheck)),normal_rows=len(ns),force_cap_mps=-A['maxPenBias'],mixed_lin_J=mixed_lin,mixed_rot_J=mixed_rot,mixed_J=mixed_lin+mixed_rot,
                A_ordinal=start,V_ordinal=end)
            line={**pinfo,'pass':k,'side':side,'elapsed_us':A['elapsedTime']*1e6,'stage':'velocity' if k==65 else 'position',
                  **normal,**friction,**total,**actual,**resid,**diagnostic,
                  **xyz('before','v','mps',a),**xyz('before','u','sqrtJ',b),**xyz('after','v','mps',x),**xyz('after','u','sqrtJ',y),
                  **xyz('normal','du','sqrtJ',uN),**xyz('friction','du','sqrtJ',uT)}
            allpass.append(line)
            parts.append(line)
            cursor_v=x;cursor_u=y
        # Distinguish the frozen inertia used to solve from inertia at the integrated pose.
        dvbits=mul(sub(vf,vi),m)
        Hf=T(EF,I,wf,1);Hi=T(E,I,wi,1)
        host=block('host',dvbits,sub(Hf,Hi),m*subKE(vi,vf),.5*(dot(wf,Hf)-dot(wi,Hi)))
        frozen=record_actual('frozen',vi,ui,vf,uf,m,E,I)
        basis=diffblocks('basis',('host',host),('frozen',frozen))
        exitcorr=record_actual('exit',cursor_v,cursor_u,vf,uf,m,E,I)
        between=agg(interlogs)
        flowkeys=list(normal)+list(friction)+list(total)+list(actual)+list(resid)+['n_delta_Ns','tangent_delta_0_Ns','tangent_delta_1_Ns','mixed_lin_J','mixed_rot_J','mixed_J']
        net={key:fsum(row[key]for row in parts) for key in flowkeys}
        sideflow={side+'_'+key:fsum(row[key]for row in parts if row['side']==side) for side in ('left','right')for key in list(normal)+list(friction)+list(total)}
        stages={st+'_'+key:fsum(row[key]for row in parts if row['stage']==st) for st in ('position','velocity')for key in list(normal)+list(friction)+list(total)}
        residual=diffblocks('residual',('host',host),('contact',{k:net[k]for k in total}))
        terms={**entry,**between,**exitcorr,**basis,**net}
        closure={k.replace('residual_','closure_'):residual[k]-fsum(terms[k.replace('residual_',e+'_')]for e in ('entry','between','roundoff','exit','basis'))for k in residual}
        outomega=T(E,I,cursor_u,-.5)
        outwerr=mag(sub(wf,outomega)); outverr=mag(sub(vf,cursor_v))
        check('post_omega_vs_BITS_rad_s',outwerr);check('post_velocity_vs_BITS_mps',outverr)
        check('closure_J',closure['closure_dK_J'])
        check('closure_dp_Ns',mag(vecn(closure,'closure_dp','Ns')))
        check('closure_dL_Nms',mag(vecn(closure,'closure_dL','Nms')))
        check('host_vs_contact_dK_J',residual['residual_dK_J'])
        check('host_vs_contact_dp_Ns',mag(vecn(residual,'residual_dp','Ns')))
        check('host_vs_contact_dL_Nms',mag(vecn(residual,'residual_dL','Nms')))
        diag=dict(patches=len(parts),start_to_first_A_du_sqrtJ=mag(sub(ui,raw_u)),end_omega_error_rad_s=outwerr,end_velocity_error_mps=outverr,
                  sum_gap_patch_dK_J=between['between_dK_J'],peak_patch_error_J=max(abs(r['roundoff_dK_J'])for r in parts),
                  peak_tangent_F_vs_V_Ns=max(r['tangent_F_vs_V_Ns']for r in parts),plate_mass_kg=m,
                  **xyz('plate','inertia','kgm2',I),**xyz('pre','scaled_omega','sqrtJ',raw_u),**xyz('post','scaled_omega','sqrtJ',cursor_u))
        st={**pinfo,**net,**host,**residual,**entry,**between,**exitcorr,**basis,**closure,
            **outer(vi,wi,m,E,I,'start'),**outer(vf,wf,m,EF,I,'end'),**diag,**sideflow,**stages}
        allsteps.append(st)
        if frame in (19,20):
            print(mode,frame,'px',*[f'{st[t+"_dp_x_Ns"]:+.8f}' for t in ['normal','friction','host','residual']],'dK',*[f'{st[t+"_dK_J"]:+.8f}'for t in ['normal','friction','host','residual']])
def vecn(row,k,u):return tuple(row[f'{k}_{c}_{u}']for c in 'xyz')
def save(name,items):
    assert len(items)>0 and all(list(r)==list(items[0])for r in items)
    with (here/(name+'.csv')).open('w',encoding='utf8',newline='') as f:
        wr=csv.DictWriter(f,list(items[0]));wr.writeheader();wr.writerows(items)
    (here/(name+'.json')).write_text(json.dumps(items,allow_nan=False,separators=(',',':')),encoding='utf8')
if __name__=='__main__':
    for mode in [0,4,6,3]:samples(mode)
    print(dict(quality))
    assert len(allpass)==4*43*65 and len(allsteps)==4*23
    save('steps',allsteps);save('passes',allpass)
    save('focus-steps',[r for r in allsteps if r['frame'] in (19,20)])
    save('focus-passes',[r for r in allpass if r['frame'] in (19,20)])
    (here/'validation.json').write_text(json.dumps(quality,indent=2),encoding='utf8')
