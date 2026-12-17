#version 430
uniform sampler2D img,zbuf;
uniform float tm;
uniform sampler2D mist;
uniform vec3 source;
uniform float aspect;
in vec2 uv;out vec4 frag;
float depth(vec2 s){return .045/(1.0000865-texture(zbuf,s).r);}
vec3 film(vec3 c){return (c*(2.51*c+.03))/(c*(2.43*c+.59)+.14);}
void main(){
 float z=depth(uv);
 vec3 f=textureLod(img,uv,0.).rgb;
 vec2 d=1./vec2(textureSize(img,0));
 vec3 tr=textureLod(img,uv+d*vec2(.73,.73),0.).rgb;
 vec3 tl=textureLod(img,uv+d*vec2(-.73,.73),0.).rgb;
 vec3 br=textureLod(img,uv+d*vec2(.73,-.73),0.).rgb;
 vec3 bl=textureLod(img,uv-d*.73,0.).rgb;
 vec3 avg=(tr+tl+br+bl)*.25;
 float edge=length(f-avg);
 f=mix(f,avg,.49*smoothstep(.069,.282,edge));
 vec3 a=textureLod(img,uv,3.).rgb;
 vec3 b=textureLod(img,uv,5.).rgb;
 float occ=0.;
 vec2 dir=vec2(.889,.458);
 float radius=clamp(.067/z,.003,.043);
 for(int i=1;i<=12;i++){
  vec2 dp=dir*vec2(.56,1.)*(radius*float(i)/12.);
  float dz=z-depth(uv+dp);
  occ+=smoothstep(.002,.037,dz)*(1.-smoothstep(.052,.51,dz));
  dir=mat2(-.737,.676,-.676,-.737)*dir;
 }
 f*=1.-.91*occ/12.;
 if(tm>33.49&&z>4.25){
  vec3 bg=vec3(0.);float w=0.;
  for(int j=1;j<=24;j++){
   vec2 st=uv+vec2(.0113,.02)*sqrt(float(j)/24.)*dir;
   float take=step(.999,textureLod(img,st,2.6).a);
   bg+=take*textureLod(img,st,2.6).rgb;w+=take;
   dir=mat2(-.737,.676,-.676,-.737)*dir;
  }
  f=mix(f,w>0.?bg/w:f,smoothstep(4.25,5.28,z));
 }
 if(tm>6.49&&tm<10.35&&z>2.3)f=mix(f,a,smoothstep(2.3,3.4,z));
 if(tm>=10.35&&tm<33.49){
  vec2 dim=vec2(textureSize(mist,0));
  vec2 center=floor(uv*dim-.5)+.5;
  vec2 w=uv*dim-center;
  vec4 vol=vec4(0.);
  float total=0.;
  for(int i=0;i<4;i++){
   vec2 idx=vec2(i%2,i/2);
   vec2 st=(center+idx)/dim;
   vec2 a=mix(1.-w,w,idx);
   float dz=abs(depth(st)-z)/max(1.,z);
   float amount=a.x*a.y/(.002+dz*dz);
   vol+=texture(mist,st)*amount;total+=amount;
  }
  vol/=max(.000001,total);
  float factor=smoothstep(5.9,8.7,z)*smoothstep(10.47,12.34,tm);
  f=mix(f,f*(1.-vol.a)+vol.rgb,factor*.84*smoothstep(.46,.86,textureLod(img,uv,0.).a));
 }
 f+=max(a-.66,0.)*.112+max(b-.42,0.)*.177;
 vec2 v=(uv-source.xy)*vec2(1.77778,1.);
 f+=vec3(1.,.467,.087)*source.z*(exp(-length(v)*32.)*.85+.072*exp(-abs(v.y)*129.-abs(v.x)*8.));
 f*=vec3(1.012,.985,.978);
 
 if(tm<6.49 || (tm>10.35&&tm<16.2) || (tm>28.0&&tm<33.49)){
  float nearfield=1.-smoothstep(1.08,tm<6.49?3.68:2.63,z);
  f=mix(f,textureLod(img,uv,1.+nearfield*3.).rgb,nearfield*.92);
 }
 if(tm>6.49&&tm<10.35){
  float focus=tm<8.436?1.41:1.945;
  float coc=clamp(abs((z-focus)/max(.31,z))-.026,0.,1.);
  f=mix(f,textureLod(img,uv,1.+coc*4.5).rgb,smoothstep(.015,.52,coc));
 }
 float flash=exp(-pow(abs(tm-11.61)*2.25,2.));
 f+=vec3(.066,.033,.009)*flash;
 vec2 t=uv-.5;
 f*=1.-dot(t,t)*.77;
 float gain=mix(.853,.677,smoothstep(10.48,13.1,tm));
 float ext=smoothstep(10.2,13.,tm);
 f*=mix(vec3(1.014,.985,.977),vec3(.928,1.,1.077),ext);
 float y=dot(f,vec3(.24,.68,.08));
 f=mix(vec3(y),f,.906);
 vec3 c=pow(clamp(film(f*gain),0.,1.),vec3(.49));
 c+=vec3(-.006,.014,.021)*(1.-smoothstep(.06,.47,c.g));
 c*=.968+.032*c;
 c+=vec3(.007,.004,.003);
 c=mix(vec3(dot(c,vec3(.21,.72,.07))),c,1.006);
 c*=smoothstep(0.,.64,tm)*(1.-smoothstep(37.12,38.,tm));
 float grain=fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));
 frag=vec4(c+(grain-.5)*.009,1.);
}
