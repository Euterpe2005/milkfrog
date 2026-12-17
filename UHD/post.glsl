#version 430
uniform sampler2D img,zbuf;
uniform float tm;
uniform vec2 px;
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
 f=mix(f,avg,.37*smoothstep(.069,.282,edge));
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
 f*=1.-.72*occ/12.;
 if(tm>14.16&&z>4.25){
  vec3 bg=vec3(0.);float w=0.;
  for(int j=1;j<=24;j++){
   vec2 st=uv+vec2(.0113,.02)*sqrt(float(j)/24.)*dir;
   float take=step(.999,textureLod(img,st,2.6).a);
   bg+=take*textureLod(img,st,2.6).rgb;w+=take;
   dir=mat2(-.737,.676,-.676,-.737)*dir;
  }
  f=mix(f,bg/max(w,1.),smoothstep(4.25,5.28,z));
 }
 if(tm>4.49&&tm<6.29&&z>2.3)f=mix(f,a,smoothstep(2.3,3.4,z));
 f+=max(a-.66,0.)*.106+max(b-.52,0.)*.196;
 float flash=exp(-pow(abs(tm-7.33)*2.25,2.));
 f+=vec3(.066,.033,.009)*flash;
 vec2 t=uv-.5;
 f*=1.-dot(t,t)*.51;
 float gain=mix(.94,.715,smoothstep(6.44,8.7,tm));
 vec3 c=pow(clamp(film(f*gain),0.,1.),vec3(.454545));
 c=mix(vec3(dot(c,vec3(.21,.72,.07))),c,1.058);
 c*=.68+.32*smoothstep(0.,.36,tm);
 float grain=fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));
 frag=vec4(c+(grain-.5)*.0038,1.);
}
