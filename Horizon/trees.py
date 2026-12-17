from atelier import *
points=[]
bark=[.068,.023,.014]
def tree(x,y,z,h):
 p=V([x,y,z]);q=p+V([.068,.07,.36])*h
 stick(p,q,.066*h,bark,18,.042*h)
 for i in range(6):
  a=i*2.4
  d=V([cos(a),sin(a),U(.13,.8)])
  r=q+d*.255*h
  stick(q,r,.031*h,bark,18,.018*h)
  for j in range(4):
   b=a+U(-1,1);s=r+h*V([cos(b)*.173,sin(b)*.177,U(.03,.364)])
   stick(r,s,.016*h,bark,18,.006*h)
   points.append([*s,h,U(0,1)])
for s in [-1,1]:
 tree(3.45*s,4.33,-.4,2.49)
 tree(3.55*s,-7.79,-.39,2.15)
for x,y,z,h in [(-6.9,20,2,3.26),(6.8,32,3,5.71),(10.6,16,.86,3.5),(-11,17,4.8,2.79),(14,23,7,3.24),(-16,35,8.8,4.12),(21,41,12.,4.88)]:
 for i in range(10):
  a=U(-3.6,.3)
  if sin(a)<-.84:continue
  tree(x+cos(a)*h*.829,y+sin(a)*h*.839,z-.14*h,U(.87,1.99))
q=V(points);idx=np.repeat(np.arange(len(q)),89);q=q[idx]
size=q[:,3:4]
m=q[:,:3]+size*rng.normal(size=(len(q),3))*[.089,.088,.051]
a=U(0,tau,(len(q),1))
ex=size*U(.012,.039,(len(q),1))*np.column_stack([np.sin(a),np.cos(a),U(-.88,.68,len(q))])
ey=size*U(.008,.026,(len(q),1))*np.column_stack([np.cos(a),-np.sin(a),U(-.49,.63,len(q))])
v=np.stack([m-ex,m-ey,m+ex,m+ey],1)
n=np.repeat(unit(np.cross(ex,ey))[:,None],4,axis=1)
color=np.array([.51,.018,.012])+q[:,4:5]*[.43,.168,.008]
color*=U(.24,1.36,(len(q),1))
make(v,n,np.repeat(color[:,None],4,axis=1),37,(np.arange(len(q))[:,None,None]*4+np.array([[0,1,2],[2,3,0]])).reshape(-1,3))
save('maples')
