#version 430
in vec2 uv;out vec4 frag;
uniform float weather;
uniform mat4 inv;uniform vec3 eye;uniform int season;uniform sampler2D clouds;uniform sampler3D vapor;
void main(){
 vec4 d=inv*vec4(uv*2.-1.,1.,1.);
 vec3 v=normalize(d.xyz/d.w-eye);
 vec3 sun=normalize(vec3(-.207,1.,.168));
 float horizon=smoothstep(.01,.21,v.z);
 float advection=.0076*sin(.049*weather)+.0041*sin(.0173*weather);
 float northern=smoothstep(.047,.61,length(v-sun));
 float yaw=atan(v.x,v.y)+advection*northern*horizon;
 vec2 st=.5+vec2(yaw/6.283185307,asin(clamp(v.z,-1.,1.))/3.141592654);
 vec3 sky=textureLod(clouds,st,0.).rgb;
 sky=mix(vec3(.58,.61,.69),sky,smoothstep(-.18,.075,v.z));
 if(season==2 || season==3){
  vec3 s=normalize(vec3(-.185,1.,.289));
  float d=length(v-s);
  vec3 color=season==2?vec3(.086,.109,.234):vec3(.026,.082,.168);
  float light=season==2?.25:.095;
  sky=color*(.48+.84*exp(-abs(v.z)*3.94)) + min(sky,vec3(2.))*vec3(light,light,light*1.5);
  sky+=vec3(.24,.35,.49)*exp(-d*6.);
  float dist=d/.057;
  vec3 U=normalize(cross(s,vec3(0.,0.,1.)));
  vec3 W=cross(U,s);
  vec2 xy=vec2(dot(v,U),dot(v,W))/.057;
  float z=sqrt(max(.0,1.-dot(xy,xy)));
  vec3 loc=vec3(xy,z)*vec3(1.,1.1,.69)+vec3(.53,.701,.19);
  float basalt=textureLod(vapor,loc*.0231,.0).r;
  float dust=textureLod(vapor,loc*.0615,.0).r;
  float regolith=textureLod(vapor,loc*.232,.0).r;
  float m=smoothstep(.467,.728,.62*basalt+.28*dust+.23*regolith);
  float rim=smoothstep(.0,.64,z);
  vec3 luna=mix(vec3(.556,.624,.739),vec3(1.47,1.498,1.56),.113+.72*m+.136*regolith);
  luna*=.71+.42*rim+.261*xy.x-.05*xy.y;
  if(season==2)luna*=vec3(1.18,.985,.834);
  float haze=smoothstep(.42,.83,textureLod(vapor,v*vec3(.035,.037,.343)+.2,0.).r);
  float edge=.51*fwidth(dist);
  sky=mix(sky,luna+sky*.071,1.-smoothstep(.99-edge,1.005+edge,dist));
  sky+=vec3(.125,.174,.25)*exp(-dist*1.47);
  sky=mix(sky,vec3(.201,.27,.39)*(.47+.29*exp(-dist*.67)),.174*haze);
 }
 frag=vec4(sky,1.);
}
