#version 430
in vec3 pos,nrm,col,pivot;
in vec4 illum;out vec4 lightBake;
in float id;
uniform float tm,clockTime,stroke;
uniform int season;
uniform mat4 M,T;
uniform sampler3D vapor;
out vec3 p,n,c,l;
flat out int k;out vec2 leaf;
vec3 deformWhale(vec3 xyz){
 float u=clamp((6.91-xyz.x)/14.,0.,1.);
 float f=clamp((abs(xyz.y)-1.31)/2.87,0.,1.)*clamp((xyz.x+1.25)/.94,0.,1.);
 float bend=pow(u,2.93);
 float phi=stroke-u*5.56;
 xyz.z+=(.087+1.54*bend)*sin(phi)+.646*f*sin(stroke+.72)+.216*f*f*sin(2.*stroke-1.39);
 xyz.y+=.31*sin(phi+1.35)*u*u;
 xyz.x-=.157*bend*sin(stroke*2.-.31)+f*.13*cos(stroke+.72);
 return xyz;
}
uniform float koiVariant;
vec3 finbeat(vec3 v,float beat){
 float u=clamp((.419-v.x)/.991,0.,1.);
 float phase=beat-5.49*u;
 float offset=sin(phase);
 v.y+=(.009+.157*pow(u,2.596))*offset;
 v.x+=.034*pow(u,2.194)*offset*offset;
 v.z+=.009*u*sin(beat*.71+2.*u);
 return v;
}
void main(){
 lightBake=illum;
 p=(T*vec4(pos,1.)).xyz;l=pos;n=mat3(T)*nrm;c=col;k=int(id+.5);
 if(k>=1 && k<=3)l=pivot;
 if(k>=30&&k<=33){
  vec3 v=deformWhale(pos);
  vec3 dx=deformWhale(pos+vec3(.003,0.,0.))-v;
  vec3 dy=deformWhale(pos+vec3(0.,.003,0.))-v;
  vec3 dz=vec3(0.,0.,.003);
  n=normalize(mat3(T)*(cross(dy,dz)*nrm.x+cross(dz,dx)*nrm.y+cross(dx,dy)*nrm.z));
  p=(T*vec4(v,1.)).xyz;
 }
 if(k==49){
  float group=floor(c.b+.0001);
  float scale=pivot.x;
  float t=tm-19.;
  float rate=clockTime*(6.59+.143*c.g)+c.g;
  float stroke=.23+.77*smoothstep(-.71,.54,sin(.781*clockTime+c.g*.73));
  float blend=sin(rate-1.27*c.r)+.161*sin(2.*rate+.24);
  float arc=.118+.082*sin(.82*clockTime+c.g)+.71*stroke*blend;
  float theta=sign(pivot.y)*arc*smoothstep(.002,.196,c.r);
  float dihedral=sin(theta),span=cos(theta);
  vec2 flap=mat2(span,dihedral,-dihedral,span)*pivot.yz;
  p.yz+=flap-pivot.yz;
  n.yz=mat2(span,dihedral,-dihedral,span)*n.yz;
  p.x+=.123*scale*c.r*c.r*sin(rate-2.4)*stroke;
  float speed=1.06+group*.21;
  p+=vec3(-speed*t,.18*t,.41*sin(.61*t+.61*19.+group*3.)+.086*sin(1.11*tm+c.g)+.084*t);
  p.z+=.036*sin(clockTime*6.11+c.g);
  if(season==5 && group==1.)p.y-=1.96;
 }
 if(pivot.z>2.67){
  float seed=dot(pivot.xy,vec2(1.71,2.65));
  float heave=.031*sin(seed+clockTime*1.52)+.013*sin(seed*2.4+clockTime*2.34);
  float tilt=.0112*cos(seed+1.51*clockTime)+.003*sin(seed*1.65+clockTime*2.25);
  vec3 axis=vec3(-.62,.78,0.);
  p+=tilt*cross(axis,p-pivot)+vec3(.014*sin(clockTime+seed),.013*cos(clockTime*.9+seed),heave);
  n=normalize(n+tilt*cross(axis,n));
 }
 if(k==60){
  float bow=(1.-c.r*c.r)*sin(c.g*21.99115);
  p.y+=.057*bow*sin(clockTime*1.66+p.x*2.6+p.z*1.25);
 }
 if(k==61){
  p.z+=.36*clockTime+.061*sin(c.r+clockTime);
  p.x+=.21*sin(.67*clockTime+c.r)+.09*clockTime;
  p.y+=.193*cos(c.r+.81*clockTime);
 }
 if(k==71||k==72){
  float u=clamp((clockTime-55.5)/4.4,0.,1.);
  if(k==72){
   float a=.19+.64*sin(clockTime*87.);
   p.zy=vec2(p.z+sin(a)*abs(p.y),p.y*cos(a));
  }
  p+=vec3(-.14+.29*u-.86*pow(1.-u,7.)+1.66*pow(u,8.),20.78+.073*cos(11.*u),4.13+.036*sin(13.*u)+.22*pow(1.-u,6.)+.51*pow(u,5.));
 }
 if(k==67||k==68){
  float gust=sin(.93*clockTime+.78*pos.x+.42*pos.y);
  p.x+=.018*gust+.006*sin(3.42*clockTime+pos.z*7.);
  p.z+=.009*gust;
 }
 if(k==64){
  float age=fract(c.r+clockTime*.106);
  p.z+=.31*sin(c.g+age*17.);
  p+=vec3(1.18*age+.37*sin(age*16.+c.g),.291*cos(age*23.+c.g),-age*6.21);
 }
 if(k==50){
  p+=vec3(.33*sin(.671*tm+c.r),.206*cos(c.r+.465*tm),.266*sin(.77*tm+c.r*3.));
 }
 if(k==41){
  float u=fract(c.r+clockTime*.50945);
  p+=vec3(c.g*(1.49*u+.22)+.46*u*u,-2.31*u-.87*c.b*u-.141*c.b,-18.9*u*u+.71*u*c.g+.484*u*c.b*c.b);
 }
 if(k==12||k==40){
  float flight=max(1.9,floor(c.y*.5)*.1);
  float u=mod(c.y,2.);
  float ph=26.*(u-clockTime/flight)+3.*c.z;
  vec3 st=vec3(pos.x*.142,(u-clockTime/flight)*.37,c.z*.21);
  float chop=textureLod(vapor,st,0.).r-.5;
  float detail=textureLod(vapor,st*2.97,0.).r-.5;
  float lift=smoothstep(.0,.06,u);
  p+=vec3(.074*detail+.092*chop,.119*chop+.05*detail,.112*chop+.058*detail)*(.19+.81*lift);
  p.xy+=u*vec2(.094*sin(ph)+.052*sin(ph*2.42),.102*cos(ph*.875));
  float shear=textureLod(vapor,st*1.736+.46*chop,0.).r-.5;
  p+=vec3(.065*shear,.081*detail*shear+.073*shear,.076*detail)*(.17+lift*.83)*(k==40?1.:.766);
   // The flanks of each jet draw ambient air inwards and shed droplets.
   // Advection is along flight time so the narrow runs widen on the descent.
   float fringe=smoothstep(.48,.998,abs(c.x));
   vec3 jet=vec3(pos.x*.49+c.b*.011,.07*pos.y+c.b*.11,(u-clockTime/flight)*1.89);
   float curl=textureLod(vapor,jet,0.).r-.5;
   float filaments=textureLod(vapor,jet*2.17+vec3(.1,.24,.53),0.).r-.5;
   float entrain=.23+.77*smoothstep(.0,.21,u);
   float drift=mix(.021,.196,fringe)*entrain;
   p+=vec3(drift*(curl+.52*filaments),(.037+.031*fringe)*filaments*entrain,.035*curl*entrain);

 }
 int j=gl_VertexID%4;leaf=vec2(j==0?-1.:(j==2?1.:0.),j==1?-1.:(j==3?1.:0.));
 if(k==86 || k==87 || k==88){
  // One wind field for bark, twigs, petioles and the folded blade.
  float gust=sin(dot(l,vec3(.91,.322,.671))-.911*clockTime);
  float gust2=sin(dot(l,vec3(2.34,1.15,1.8))-2.89*clockTime);
  float h=smoothstep(-.25,1.28,l.z);
  p+=h*(.0121*gust+.0053*gust2)*vec3(1.,.45,.44);
  if(k==86){
   leaf=pivot.xy;
   float wave=(.72+.25*gust)*sin(5.63*clockTime+dot(l,vec3(3.418,1.134,2.66)));
   p+=n*(.0065*wave+.005*gust2)*dot(leaf,leaf);
   n=normalize(n+vec3(.071*wave*leaf.x,.08*wave*leaf.y,0.));
  }
 }
 if(k>=89 && k<=94){
  leaf=pivot.xy;
  float wind=.006*sin(.86*clockTime+2.54*l.x+.81*l.y);
  if(k==89||k==90||k==91)p+=vec3(.34,.7,.46)*wind*leaf.y*leaf.y*smoothstep(.91,3.7,l.y);
 }
 if(k>=106&&k<=108){
  vec3 anchor=pos.x< -1.93?vec3(-2.863,32.71,2.951):vec3(-1.009,31.863,2.951);
  float phi=dot(anchor,vec3(4.27,1.13,.0));
  float T0=clockTime-70.16;
  float wind=.027*sin(T0*1.63+phi)+.015*cos(.97*T0+phi);
  if(k==108){
   p.xy+=vec2(.118*sin(T0*.749+pos.x*1.74),.093*sin(T0*1.37+pos.y*.87));
   float R=length(p.xy-vec2(-1.647,32.472))-.826*(clockTime-70.226);
   p.z+=.0012*cos(7.84*p.y+clockTime)+.0047*exp(-48.*R*R)*cos(38.*R);
  }else{
   p.xy+=vec2(wind,.023*sin(T0*1.13+phi));
   p.z+=.0052*sin(T0*2.1+phi)+.048*(pos.x-anchor.x)*sin(T0*2.56+phi);
   if(k==107)p.x+=.007*cos(6.18*T0+phi)*smoothstep(.06,.102,pos.z-anchor.z);
  }
 }
 if(k>=103&&k<=105){
  float beat=(clockTime-70.16)*(7.41+.61*koiVariant)+2.41*koiVariant;
  vec3 v=finbeat(pos,beat);
  if(k==104&&c.b>.5&&c.b<1.5)v.z+=.038*c.x*c.x*sin(beat+pos.y*9.);
  vec3 dx=finbeat(pos+vec3(.001,0.,0.),beat)-finbeat(pos,beat);
  n=normalize(mat3(T)*vec3(dot(nrm,vec3(.001,-dx.y,-dx.z)),nrm.y*dx.x,nrm.z*dx.x));
  p=(T*vec4(v,1.)).xyz;
  // Apparent depth through the water-air interface.
  p.z=2.95+(p.z-2.95)*.752;
 }
 if(k>=96&&k<=100){
  // Coupled armillary axes. Every nested ring has its own clearance.
  float j=float(k-96);
  float t=clockTime-15.;
  float tilt=.21+.68*j;
  float inclined=.119*sin(t*.18+1.474*j)+.082*(j-1.5);
  if(k==100)inclined=1.13+.102*sin(.23*t);
  float a=tilt,cs=cos(a),sn=sin(a);
  vec3 ax=vec3(cs,sn,0.);
  mat3 K=mat3(0.,.0,-sn,0.,0.,cs,sn,-cs,.0);
  mat3 tiltM=mat3(1.)+sin(inclined)*K+(1.-cos(inclined))*K*K;
  float spin=t*(j==1.?-.061:j==2.?.037:j==3.?-.044:j==4.?-.169:.007);
  mat3 turn=mat3(cos(spin),sin(spin),0.,-sin(spin),cos(spin),0.,0.,0.,1.);
  float run=t*(.056+.031*j)*(1.-2.*mod(j,2.));
  vec3 b=vec3(sn,-cs,0.);
  mat3 S=mat3(0.,.0,-b.y,0.,0.,b.x,b.y,-b.x,.0);
  mat3 axis=mat3(1.)+sin(run)*S+(1.-cos(run))*S*S;
  mat3 Q=mat3(T)*turn*tiltM*axis;
  p=T[3].xyz+Q*pos;
  n=Q*nrm;
 }
 if(k==95){
  float life=c.y,age=fract(c.x+clockTime/life);
  float t=life*age;
  vec3 vel=nrm+vec3(.23*t,.184*t,-9.81*t);
  p=pos+nrm*t+vec3(.115,.092,-4.905)*t*t;
  p+=vec3(.017*sin(pos.y*26.+t*17.),.019*cos(pos.x*9.+t*12.),0.)*t;
  int i=gl_VertexID%3;
  vec3 V=normalize(vec3(M[0][3],M[1][3],M[2][3]));
  vec3 width=normalize(cross(V,vel));
  vec3 longAxis=normalize(cross(width,V));
  float radius=c.z*smoothstep(.0,.036,t)*(1.-smoothstep(.76,1.,age));
  float len=.00264*length(cross(vel,V))*smoothstep(.002,.007,c.z);
  n=-V;
  p+=width*(i==0?-1.17:(i==1?1.17:0.))*radius+longAxis*((i==2?1.7:-.94)*(radius+len));
  leaf=vec2(i==0?-1.15:(i==1?1.15:0.),i==2?1.48:-.82);
  c=vec3(age,fract(c.x*223.145),radius);
 }
 gl_Position=M*vec4(p,1.);
}
