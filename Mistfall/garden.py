"""A narrow tip and asymmetric curl for the foreground lotus and a continuous
abdomen for its damselfly. Vertex order and baked visibility samples stay intact.
"""
import numpy as np

def normal(a):
    return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-10)

def refine(v):
    # The axial cup is the first patch of the largest flower in world.pond().
    centre=np.array([.19,21.,2.953+.86*.81])
    start=centre+.86*np.array([.028,0.,-.01])
    inds=np.flatnonzero(v[:,9]==79)
    root=inds[np.argmin(np.linalg.norm(v[inds,:3]-start,axis=1))]
    assert np.linalg.norm(v[root,:3]-start)<1.e-5
    # The calyx stays green below the blossom, warming to a soft rose
    # at the base of the corolla, between individual overlapping blades.
    calyx=v[root-170:root].reshape(10,17,10)
    assert np.all(calyx[:,:,9]==66)
    calyx[:,:,:2]=centre[:2]+(calyx[:,:,:2]-centre[:2])*1.17
    calyx[:,:,2]+=.009
    calyx[:,:,6:9]=np.array([.084,.156,.027])+np.linspace(0.,1.,10)[:,None,None]*[.547,.073,.082]
    j=root+6*41
    cup=v[root:j]
    # Six small overlapping lobes cradle the golden receptacle.
    q=np.linspace(.0,2.*np.pi,41)[None,:];u=np.linspace(0.,1.,6)[:,None]
    r=.038+.022*u+.021*np.sin(u*2.51)+.004*u*np.cos(q*7.)
    h=.014+.19*u+.019*u**3*np.sin(q*6.)
    xyz=centre+.86*np.stack([r*np.cos(q),r*np.sin(q),h],axis=2)
    cup[:,:3]=xyz.reshape(-1,3)
    cup[:,3:6]=normal(np.cross(np.gradient(xyz,axis=1),np.gradient(xyz,axis=0))).reshape(-1,3)
    cup[:,6]=np.repeat(np.linspace(.04,.939,6),41)
    cup[:,7]=np.tile(np.linspace(0,2.*np.pi,41),6)
    cup[:,8]=1.78
    petals=v[j:j+26*39*31].reshape(26,39,31,10)
    assert np.all(petals[:,:,:,9]==79)
    for n,petal in enumerate(petals):
        t,w,b=petal[:,:,6:9].astype('f8').transpose(2,0,1)
        ring=np.searchsorted([8,15,21,26],n,side='right')
        count=[8,7,6,5][ring]
        k=n-[0,8,15,21][ring]
        phase=n*2.39996323
        spin=[1.06,1.38,1.22,1.377][ring]+(k+ring*.451)*2.*np.pi/count+.041*np.cos(phase)
        bell=np.sin(t*np.pi)
        tip=t**4.32
        # The alternate edges of successive petals pass over and under each
        # other. Petal bases wrap around the receptacle so no hub is exposed.
        width=1.343*(1.+1.173*t-.791*t*t)*(1.-t)**.48
        angle=spin+np.pi/count*w*width+.117*t+.051*np.sin(phase)*t**2
        angle+=.021*bell*np.sin(phase*.73+t*5.4)
        span=[.617,.484,.364,.229][ring]*(1.+.061*np.sin(phase))
        radius=(.042+.009*ring)+span*(.993*t+.007*t**3)+.053*(ring/3.)*bell
        radius+=.009*bell*(1.-w*w)+.014*bell*np.sin(2.43*phase)*w
        radius+=.018*tip*np.sin(phase*1.733)+(.043-.024*b)*t**8.1
        z0=[.013,.027,.049,.081][ring]
        rise=[.131,.187,.274,.308][ring]
        z=z0+rise*t+.012*bell-.042*(ring/3.)*bell+.008*np.cos(phase*.67)*t*t
        z+=bell**.75*(.015*w*w+.026*w+.008*np.sin(phase+t*6.3)*w)
        z+=.0023*bell*np.sin(24.*w+3.*t+phase)
        z+=.006*abs(w)**4*bell*np.cos(14.*t+phase)
        z+=.021*t**6*(1.-b)*(.69+.61*np.cos(phase))
        z+=tip*(.019*np.sin(phase)-.019*ring/3.+.006*np.cos(phase*1.7))
        petal[:,:,:3]=centre+.86*np.stack([radius*np.cos(angle),radius*np.sin(angle),z],axis=2)
        xyz=petal[:,:,:3].astype('f8')
        petal[:,:,3:6]=normal(np.cross(np.gradient(xyz,axis=1),np.gradient(xyz,axis=0)))
    # Tilt the flower toward the open moonlit side of the pond. Include the
    # separately indexed filaments as well as the receptacle and anthers.
    h=np.flatnonzero((v[:,9]==69)|(v[:,9]==79))
    h=h[(np.linalg.norm(v[h,:2]-centre[:2],axis=1)<.741)&(abs(v[h,2]-centre[2])<.49)]
    n=normal(np.array([-.014,-.029,.999]))
    u=normal(np.cross([0.,1.,0.],n))
    rotation=np.stack([u,np.cross(n,u),n])
    v[h,:3]=centre+(v[h,:3]-centre)@rotation
    v[h,3:6]=v[h,3:6]@rotation
    # Rotate each segment into the tangent of the abdomen so slender joints
    # overlap all the way through the bend, including in the side view.
    ids=np.flatnonzero(v[:,9]==71)[:11*54]
    assert np.all(np.diff(ids)==1)
    segments=v[ids[0]:ids[0]+len(ids)].reshape(11,54,10)
    for i,segment in enumerate(segments):
        anchor=np.array([-.009*i,0.,-.00032*i*i])
        direction=normal(np.array([.009,0.,.00064*i]))
        z=np.array([-direction[2],0.,direction[0]])
        axes=np.array([direction,[0.,1.,0.],z])
        local=segment[:,:3]-anchor
        local[:,0]*=1.+.044*i
        segment[:,:3]=anchor+local@axes
        n=segment[:,3:6].astype('f8')
        n[:,0]/=1.+.044*i
        segment[:,3:6]=normal(n@axes)
    # Reduce the dark timber foot so the folded paper can shade it.
    for i in light_starts(v):
        foot=v[i-35:i]
        assert np.all(foot[:,9]==18)
        centre=(foot[:,:3].min(0)+foot[:,:3].max(0))*.5
        foot[:,:3]=centre+(foot[:,:3]-centre)*[.777,.777,.809]-[0.,0.,.011]
    return v

def light_starts(v):
    ids=np.flatnonzero((v[:,9]==19)&np.isclose(v[:,2],3.06401,rtol=0,atol=.00001))
    return ids[np.r_[True,np.diff(ids)>1]]

def float_centres():
    from atelier import C
    with np.load(C/'gardenlake.npz') as data:
        v=data['v']
    starts=light_starts(v)
    assert len(starts)==83
    for first in starts:
        p=(v[first:first+54,:3].min(0)+v[first:first+54,:3].max(0))*.5
        if np.linalg.norm(p[:2]-[-2.74,32.65])<.318:
            continue
        p[2]=2.965
        yield p

def flower_details():
    """Add a second tier of pollen, fine filaments and beads on the actual petal skins."""
    from atelier import C, ball, chain
    centre=np.array([.19,21.,2.953+.86*.81])
    n=normal(np.array([-.014,-.029,.999]))
    u=normal(np.cross([0.,1.,0.],n))
    rotation=np.stack([u,np.cross(n,u),n])
    rng=np.random.default_rng(1287)
    for i in range(103):
        a=np.pi*2*i/103
        v=np.array([np.cos(a),np.sin(a),.0])
        near=np.array([-v[1],v[0],0.])
        z=np.array([.0,.0,1.])
        h=rng.uniform(.196,.275)
        r=rng.uniform(.111,.139)
        local=np.array([v*.061+z*.089,v*.094+z*.141,
                        v*r*.88+z*h*.787+near*.007,v*r+z*h+near*.011])
        points=centre+.86*local@rotation
        base=np.array([.827,.438,.062])*rng.uniform(.53,1.096)
        chain(points,.00153,base,69)
        ball(points[-1],np.array([.0037,.0037,.0092])*rng.uniform(.77,1.23),base*1.223,69,9)

    # Use real vertices as contact points. The refracted colour comes from
    # the hue and depth of the host petal. The meniscus clips into its skin.
    with np.load(C/'gardenlake.npz') as data:
        v=refine(data['v'])
    cup=np.flatnonzero((v[:,9]==79)&(v[:,8]>1.6))
    assert len(cup)==246 and np.all(np.diff(cup)==1)
    idx=cup[0]
    petals=v[idx+246:idx+246+26*39*31].reshape(26,39,31,10)
    for i in [1,4,5,6,12,13,16,18,19]:
        y=rng.integers(26,36)
        x=rng.integers(7,23)
        used=[]
        for j in range(rng.integers(1,5)):
            yy=np.clip(y+rng.integers(-6,6),20,37)
            xx=np.clip(x+rng.integers(-5,6),3,27)
            vertex=petals[i,yy,xx]
            if any(np.linalg.norm(p-vertex[:3])<.022 for p in used):continue
            used.append(vertex[:3])
            n=vertex[3:6]
            if n[2]<0:n=-n
            r=rng.uniform(.0042,.0084) if j==0 else rng.uniform(.0015,.0037)
            col=np.array([1.074,.78,.746])*(1.-vertex[6])+np.array([1.,.29,.331])*vertex[6]
            ball(vertex[:3]+n*.28*r,np.array([r,r,r]),col,110,14)
