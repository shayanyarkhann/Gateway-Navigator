"""Everything that pulls or pushes on the spacecraft while its engine is off."""
from importlib.resources import files
from math import factorial,sqrt
import numpy as np
from gn.constants import AU,FIELD_RADIUS,GM_EARTH,GM_MOON,GM_SUN
FIELD_DEGREE=12

def _load_field(degree=FIELD_DEGREE):
    table={}
    for line in files('gn').joinpath('data/moon_gravity.csv').read_text(encoding='utf-8').splitlines():
        if line[:1] in '#n': continue
        n,m,c,s=line.split(',')
        n,m=int(n),int(m)
        if n>degree: continue
        # The file stores scaled coefficients. This undoes the scaling.
        k=sqrt((1 if m==0 else 2)*(2*n+1)*factorial(n-m)/factorial(n+m))
        table[n,m]=(float(c)*k,float(s)*k)
    return table

FIELD=_load_field()

def _recipe(degree):
    """The gravity field boils down to two lists of numbers, V and W, mixed with fixed weights. The weights never change, so work them out once.
    This is the standard recursion from Montenbruck and Gill, section 3.2."""
    names=[(n,m) for m in range(degree+2) for n in range(m,degree+2)]
    at={q:i for i,q in enumerate(names)}
    M=np.zeros((3,2,len(names)))
    for (n,m),(C,S) in FIELD.items():
        if n>degree: continue
        up,same=at[n+1,m+1],at[n+1,m]
        half=0.5 if m else 1.0
        M[0,0,up]-=half*C
        M[0,1,up]-=half*S
        M[1,1,up]-=half*C
        M[1,0,up]+=half*S
        if m:
            low,k=at[n+1,m-1],0.5*(n-m+2)*(n-m+1)
            M[0,0,low]+=k*C
            M[0,1,low]+=k*S
            M[1,1,low]-=k*C
            M[1,0,low]+=k*S
        M[2,0,same]-=(n-m+1)*C
        M[2,1,same]-=(n-m+1)*S
    return names,M*GM_MOON/FIELD_RADIUS**2

RECIPES={n:_recipe(n) for n in(3,6,12)}

def lumps(x,y,z,degree=FIELD_DEGREE):
    """Extra pull because the Moon isn't a perfect ball, in the frame that turns with it. Works for single numbers and for whole arrays."""
    names,M=RECIPES[degree]
    R=FIELD_RADIUS
    r2=x*x+y*y+z*z
    q=R/r2
    a,b,c,d=x*q,y*q,z*q,R*q
    V,W={},{}
    for n,m in names:
        if n==m==0: V[0,0],W[0,0]=R/r2**0.5,0*x
        elif n==m:
            k=2*m-1
            V[m,m],W[m,m]=k*(a*V[m-1,m-1]-b*W[m-1,m-1]),k*(a*W[m-1,m-1]+b*V[m-1,m-1])
        else:
            f=(2*n-1)/(n-m)*c
            V[n,m],W[n,m]=f*V[n-1,m],f*W[n-1,m]
            if n>m+1:
                g=(n+m-1)/(n-m)*d
                V[n,m],W[n,m]=V[n,m]-g*V[n-2,m],W[n,m]-g*W[n-2,m]
    return M[:,0]@np.array(list(V.values()))+M[:,1]@np.array(list(W.values()))

def field_degree(r):
    """How detailed the Moon's shape needs to be at distance r. Far out, the lumps blur away."""
    return 12 if r<6000 else 6 if r<14000 else 3 if r<45000 else 0

def accel(t,r,push,sky):
    """Acceleration of one spacecraft at position r (km from the Moon's centre). push is sunlight, in km/s^2 at one AU."""
    s=sky(t)
    earth,sun=s[:3],s[3:6]
    d=sqrt(r@r)
    a=-GM_MOON/d**3*r
    for gm,p in((GM_EARTH,earth),(GM_SUN,sun)):
        g=p-r
        # The Moon is falling towards the Earth and Sun too, so only the difference matters.
        a=a+gm*(g/sqrt(g@g)**3-p/sqrt(p@p)**3)
    g=r-sun
    gg=sqrt(g@g)
    a=a+push*(AU/gg)**2*g/gg
    n=field_degree(d)
    if n:
        M=sky.moon_axes(t)
        a=a+M.T@lumps(*(float(q) for q in M@r),degree=n)
    return a

def accel_many(t,r,push,sky,degree=0):
    """Same as accel, for thousands of positions at once."""
    s=sky(t)
    size=lambda q: np.sqrt((q*q).sum(1))[:,None]
    a=-GM_MOON/size(r)**3*r
    for gm,p in((GM_EARTH,s[:,:3]),(GM_SUN,s[:,3:6])):
        g=p-r
        a+=gm*(g/size(g)**3-p/size(p)**3)
    g=r-s[:,3:6]
    a+=np.reshape(push,(-1,1))*(AU/size(g))**2*g/size(g)
    if degree:
        ca,sa,cb,sb,cc,sc=[f(s[:,6+i]) for i in range(3) for f in(np.cos,np.sin)]
        zero,one=0*ca,0*ca+1
        A=np.array([[ca,sa,zero],[-sa,ca,zero],[zero,zero,one]])
        B=np.array([[one,zero,zero],[zero,cb,sb],[zero,-sb,cb]])
        C=np.array([[cc,sc,zero],[-sc,cc,zero],[zero,zero,one]])
        M=np.einsum('ijn,jkn,kln->iln',C,B,A)
        a+=np.einsum('jin,jn->ni',M,lumps(*np.einsum('ijn,nj->in',M,r),degree=degree))
    return a
