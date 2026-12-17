#version 430
uniform sampler2D img,zbuf;
uniform float tm;
uniform sampler2D mist;
uniform vec3 source;
uniform float shutter,focusAt,bank,iris,weight;
uniform int grade;
uniform mat4 reproject;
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
 f*=1.-.91*occ/12.*(1.-smoothstep(28.,83.,z));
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
 float veil=0.;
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
  veil=vol.a*bank;
  float factor=smoothstep(1.6,5.6,z)*smoothstep(10.47,12.34,tm);
  f=mix(f,f*(1.-vol.a)+vol.rgb,factor*(.84+.16*bank)*mix(smoothstep(.46,.86,textureLod(img,uv,0.).a),1.,float(grade==5)));
 }
 if(shutter>0.&&veil<.995&&!(tm>33.49&&z>4.25)){
  vec4 last=reproject*vec4(uv*2.-1.,texture(zbuf,uv).r*2.-1.,1.);
  vec2 delta=clamp((last.xy/last.w*.5+.5-uv)*shutter,vec2(-.013),vec2(.013));
  vec3 trail=vec3(0.);
  float count=0.;
  for(int j=-3;j<=3;j++){
   vec2 tap=uv+delta*(float(j)/6.);
   float weight=1.-smoothstep(.024,.19,abs(depth(tap)-z)/max(z,.1));
   trail+=textureLod(img,tap,0.).rgb*weight;count+=weight;
  }
  vec3 mid=textureLod(img,uv,0.).rgb;
  f*=mix(clamp((.17+trail/max(count,1.))/(.17+mid),vec3(.53),vec3(1.95)),vec3(1.),veil);
 }
 if(focusAt>0.){
  float defocus=clamp(abs(1.-focusAt/max(.18,z))-.117,0.,1.);
  float mip=clamp(log2(max(1.,defocus*float(textureSize(img,0).x)*.0041)),0.,4.);
  vec3 soft=textureLod(img,uv,mip).rgb;
  f=mix(f,soft,smoothstep(.06,.87,defocus)*.77*iris);
 }
 f+=(max(a-.66,0.)*.112+max(b-.42,0.)*.177)*(1.-veil);
 vec2 v=(uv-source.xy)*vec2(1.77778,1.);
 f+=vec3(1.,.467,.087)*source.z*(exp(-length(v)*32.)*.85+.072*exp(-abs(v.y)*129.-abs(v.x)*8.));
 f*=vec3(1.012,.985,.978);
 
 if(tm<6.49 || (tm>10.35&&tm<16.2) || (tm>28.0&&tm<33.49)){
  float nearfield=1.-smoothstep(1.08,tm<6.49?3.68:2.63,z);
  f=mix(f,textureLod(img,uv,1.+nearfield*3.).rgb,nearfield*.79*(1.-smoothstep(15.2,16.2,tm)+smoothstep(28.,29.,tm)));
 }
 if(tm>6.49&&tm<10.35){
  float focus=tm<8.436?1.41:mix(1.89,2.17,smoothstep(8.6,10.2,tm));
  float coc=clamp(abs((z-focus)/max(.31,z))-.026,0.,1.);
  f=mix(f,textureLod(img,uv,1.+coc*4.5).rgb,smoothstep(.015,.52,coc));
 }
 float flash=.43*exp(-pow(abs(tm-11.61)*1.72,2.));
 f+=vec3(.066,.033,.009)*flash;
 vec2 t=uv-.5;
 f*=1.-dot(t,t)*.77;
 float gain=mix(.853,.677,smoothstep(10.48,13.1,tm));
 float ext=smoothstep(10.2,13.,tm);
 f*=mix(vec3(1.014,.985,.977),vec3(.928,1.,1.077),ext);
 float y=dot(f,vec3(.24,.68,.08));
 float dark=1.-smoothstep(.016,.39,y);
 float high=smoothstep(.27,1.28,y);
 vec3 low=vec3(.89,1.07,1.08);
 vec3 light=vec3(1.1,1.015,.92);
 if(grade==2){low=vec3(.91,.94,1.24);light=vec3(1.08,.95,.84);}
 if(grade==3){low=vec3(.83,1.11,1.09);light=vec3(.97,1.,1.16);}
 if(grade==4){low=vec3(.83,1.12,1.06);light=vec3(1.12,.99,.86);}
 if(grade==5){low=vec3(.83,1.05,1.17);light=vec3(1.07,1.01,.9);}
 float amount=grade>0?1.:smoothstep(10.5,14.1,tm);
 f*=mix(vec3(1.),mix(mix(vec3(1.),low,dark),light,high),amount);
 f=mix(vec3(y),f,mix(.906,1.035,amount));
 vec3 c=pow(clamp(film(f*gain),0.,1.),vec3(.49));
 c+=vec3(-.006,.014,.021)*(1.-smoothstep(.06,.47,c.g));
 c*=.968+.032*c;
 c+=vec3(.007,.004,.003);
 c=mix(vec3(dot(c,vec3(.21,.72,.07))),c,1.006);
 c*=smoothstep(0.,.64,tm)*(1.-smoothstep(37.12,38.,tm));
 float grain=fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));
 frag=vec4((c+(grain-.5)*.006)*weight,weight);
}
