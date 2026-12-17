#version 430
uniform sampler2D zbuf;
uniform sampler3D vapor;
uniform sampler2DShadow shadow;
uniform mat4 inv,L;
uniform vec3 eye;
uniform float tm;
in vec2 uv;out vec4 fogColor;
float sat(float f){return clamp(f,0.,1.);}
float noise(vec3 p){return textureLod(vapor,p,0.).r;}
float plume(vec3 p,vec3 loc,float w){
 float t=loc.z-p.z;
 vec2 d=(p.xy-loc.xy-vec2(t*.037,-sqrt(max(t,0.))*.65))/vec2(w+.16*t,.37+.125*t);
 return exp(-dot(d,d))*smoothstep(-.06,4.7,t);
}
void main(){
 float z=texture(zbuf,uv).r;
 vec4 a=inv*vec4(uv*2.-1.,z*2.-1.,1.);
 vec3 ray=a.xyz/a.w-eye;
 float dist=min(65.,length(ray));
 ray=normalize(ray);
 vec3 sun=normalize(vec3(-.207,1.,.168));
 float h=pow(sat(dot(ray,sun)),21.);
 vec4 accum=vec4(0.);
 float seed=fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));
 float start=min(dist,max(0.,(5.65-eye.y)/max(.1,ray.y)));
 float stepSize=(dist-start)/44.;
 for(int i=0;i<44;i++){
  float t=start+stepSize*(float(i)+seed);
  vec3 p=eye+t*ray;
  vec3 q=(p+vec3(-.21*tm,0.,-.043*tm))*vec3(.013,.012,.024);
  float a=noise(q)+.44*noise(q*2.57)+.23*noise(q*6.76)+.12*noise(q*16.52);
  float spray=plume(p,vec3(5.73,25.47,3.17),1.51)+plume(p,vec3(-7.46,16.19,2.1),.81)+plume(p,vec3(-16.5,30.3,8.93),1.05);
  float water=noise(p*.027+vec3(0.,0.,tm*.113));
  float dens=sat(.37-.097*p.z+a-1.19)+.197*sat(a-.993)*exp(-.12*abs(p.z-3.))+spray*(.21+water*.95);
  vec3 s=(L*vec4(p,1.)).xyz*.5+.5;
  float light=textureLod(shadow,s-vec3(0.,0.,.00017),0.);
  float sh=clamp(.21+.76*light+.25*(a-.91),.0,1.);
  vec3 col=mix(vec3(.069,.208,.343),vec3(1.73,.811,.316),sh*(.27+h*.58));
  col+=spray*(.2+.41*water)*vec3(.44,.73,1.);
  float k=1.-exp(-dens*stepSize*.447);
  vec3 shaft=vec3(1.,.535,.18)*(.012+h*.83)*light*stepSize*.018*(.22+.82*a);
  accum+=vec4(col*k+shaft,k)*(1.-accum.a);
  if(accum.a>.992)break;
 }
 fogColor=accum;
}
