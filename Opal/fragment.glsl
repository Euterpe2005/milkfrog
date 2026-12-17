#version 430
in vec3 p,n,c,l;
flat in int k;in vec2 leaf;
out vec4 frag;
uniform vec3 eye,root,footA,footB;
uniform float tm;
uniform sampler2D tex;
uniform sampler2DShadow depthSun;
uniform mat4 L;
vec3 sun=normalize(vec3(-.207,1.,.168));
float sat(float f){return clamp(f,0.,1.);}
float sq(vec2 x){return dot(x,x);}
vec3 lamp(vec3 pos,vec3 N,vec3 v,vec3 al,float gloss){
 vec3 a=pos-p;float d=dot(a,a);a=normalize(a);
 float spec=pow(max(0.,dot(normalize(a+v),N)),35.);
 return vec3(1.,.452,.136)*(.16+max(dot(N,a),0.))*(al+spec*gloss)*1.77/(d+.26);
}
void main(){
 vec3 V=eye-p;float dist=length(V);V=normalize(V);
 vec3 N=normalize(n);
 if(dot(N,V)<0.)N=-N;
 float outside=smoothstep(-.57,1.45,p.y)+1.-smoothstep(-8.,-5.,p.y);
 float faceLight=smoothstep(9.6,12.6,tm);
 vec3 al=c;float gloss=.075;
 float ao=1.;
 float rim=pow(1.-sat(dot(N,V)),3.);
 if(k==5||k==44||k==10||k==16||k==6){
  vec3 q=l*(k==10?.322:.67);
  vec2 st=vec2(q.x+.77*q.y+.061*q.z,q.z-.32*q.y+.23*q.x);
  if(k==6)st=q.xy;
  vec4 a=texture(tex,st*.77),b=texture(tex,st*3.44);
  float w=a.g*.69+b.g*.31;
  float veins=1.-smoothstep(.003,.043,abs(a.r+.058*b.r-.493));
  float strata=.5+.5*sin(43.*st.y+15.*a.r+5.*b.r);
  al*=max(.13,.18+1.39*w+.23*strata-.49*veins);
  vec2 bump=.26*(a.ba-.5)+.41*(b.ba-.5);
  N=normalize(N+vec3(bump.x,bump.y,bump.x+bump.y));
  float moss=smoothstep(.52,.78,a.g+.31*N.z+.28*(b.g-.5));
  if(k==5||k==10||k==44)al=mix(al,vec3(.052,.114,.027)*(.37+b.r),moss*.84);
  if(k==6){gloss=.066+.815*smoothstep(.35,.57,a.r);al*=.61+.42*b.g;}
  if(k==5)ao=.59;
 }
 if(k==7||k==8){
  vec2 tc=l.xz+vec2(.29,.54)*l.y;
  vec4 a=texture(tex,tc*.91);
  vec4 b=texture(tex,tc*vec2(4.25,.37)+vec2(.039*a.r,.04));
  vec4 e=texture(tex,tc*6.5);
  if(k==7){
   float lines=.42+.31*sin(515.*tc.x+18.*a.r+11.*b.r)+.265*sin(tc.x*2311.+b.r*24.);
   al*=.28+1.01*b.r+.36*lines+.65*(e.r-.5);
   al=mix(al,vec3(.12,.095,.07),smoothstep(.64,.88,a.r*.52+b.r*.23+e.g*.25)*.94);
   al*=.4+.6*smoothstep(.02,.38,l.z);
   N=normalize(N+vec3((b.b-.5)*.34,0.,(e.a-.5)*.26));gloss=.13;
  }else{
   float tarnish=smoothstep(.48,.75,.39*a.g+.25*b.g+.36*e.r);
   al=mix(al*.84,vec3(.014,.048,.043),tarnish*.89);
   N=normalize(N+vec3(e.ba-.5,b.g-.5)*.19);
   gloss=1.32-tarnish;
   al*=.53+.49*a.r+.27*e.g;
   al*=.64+.36*smoothstep(-.13,.32,reflect(-V,N).z);
  }
 }
 if(k==11||k==17)al*=.79+.48*texture(tex,p.xy*.68+p.z*.53).g;
 if(k==18||k==20){al*=.79+.35*texture(tex,p.xy+p.z).g;gloss=.37;}
 if(k==1)gloss=.055;
 if(k==2)gloss=.37;
 if(k==3)gloss=.0;
 float shade=1.;
 if(p.y>6.){
  vec3 s=(L*vec4(p+.014*N,1.)).xyz*.5+.5;
  if(all(lessThan(abs(s-.5),vec3(.496))))shade=texture(depthSun,s-vec3(0.,0.,.000095));
 }
 float lam=sat(dot(sun,N)*.82+.12);
 vec3 sky=vec3(.29,.472,.706)*(.63+.36*N.z);
 vec3 sunlight=vec3(2.75,1.6,.69);
 vec3 outLight=sky+sunlight*lam*shade;
 vec3 inLight=vec3(.118,.21,.33)*(.76+.34*N.z)+vec3(.24,.33,.38)*max(0.,dot(N,normalize(vec3(-.66,-1.,.53))));
 if(k<=3){
  inLight+=vec3(.5,.34,.19)*(.44+.42*N.z);
  outLight+=vec3(.72,.54,.34)*(.58+.38*N.z);
  if(k==1)al*=vec3(1.04,.91,.81);
 }
 if(k==4)al=vec3(.025,.017,.015);
 vec3 rgb=al*mix(inLight,outLight,sat(outside))*ao;
 if(p.y<3.){
  rgb+=lamp(vec3(1.8,-.98,1.72),N,V,al,gloss)+lamp(vec3(-1.8,-.98,1.72),N,V,al,gloss);
  float pool=exp(-1.78*abs(abs(p.x)-1.92)-1.8*abs(p.z-.837)-1.83*abs(sin((p.y+1.47)*1.93)));
  rgb+=al*vec3(2.11,.73,.084)*pool;
  rgb+=al*vec3(.036,.59,.81)*exp(-abs(p.z)*2.9-abs(abs(p.x)-1.66)*1.7);
  rgb+=vec3(1.,.68,.29)*al*faceLight*.79*smoothstep(-3.7,0.,p.y);
 }
 if(k==1||k==2){
  rgb+=rim*(.034+outside*.094)*vec3(1.,.75,.33);
  if(k==2)rgb+=vec3(1.,.93,.69)*pow(sat(dot(N,normalize(vec3(-.36,1.,.38)))),157.)*.24;
 }
 if(k==1&&tm<33.49){
  rgb*=vec3(.936,.839,.78)*(.68+.32*sat(.63+N.z*.93+N.x*.45));
  rgb+=vec3(1.,.71,.21)*rim*.025;
  rgb*=.94;
  if(p.y<.0)rgb+=c*vec3(.876,.319,.088)*exp(-1.94*abs(p.z-.837)-1.74*abs(sin((p.y+1.47)*1.93)))*sat(abs(N.x));
  rgb+=vec3(.46,.207,.04)*pow(sat(dot(N,normalize(vec3(-.89,.31,.44)))),6.);
 }
 if(k<=3&&tm>33.49){
  vec3 keyLight=normalize(vec3(.72,.61,.78));
  float key=pow(sat(.46+.54*dot(N,keyLight)),1.7);
  vec3 soft=vec3(.42,.267,.23)+vec3(.77,.67,.42)*key+vec3(.11,.16,.25)*N.z;
  rgb=c*soft+vec3(1.,.68,.28)*rim*.067;
  if(k==1){
   rgb.g*=.89;
   rgb*=1.-.14*exp(-sq((vec2(abs(p.x),p.z)-vec2(.146,2.24))*vec2(11.,10.)));
   rgb+=vec3(1.,.84,.47)*.08*pow(sat(dot(N,normalize(keyLight+V))),18.);
  }
  if(k==2){
   rgb=c*vec3(.66,.91,.84)*(.4+key*.82+.19*N.z)+vec3(.028,.047,.055)*rim;
   rgb+=vec3(.98,.97,.81)*.34*pow(sat(dot(N,normalize(V+vec3(.54,.24,.54)))),213.);
  }
  if(k==3)rgb=c*vec3(.57,.52,.46);
 }
 if((k==7||k==8||k==18)&&tm>8.437&&tm<10.91&&abs(l.y)<.45){
  float push=smoothstep(8.62,9.47,tm)*(1.-smoothstep(10.07,10.74,tm));
  float penumbra=exp(-sq((l.xz-vec2(.637,1.329))*vec2(5.53,5.11)));
  float arm=exp(-sq((l.xz-vec2(.359,1.29))*vec2(3.4,4.09)));
  rgb*=1.-min(.789,.683*penumbra+.32*arm)*push;
 }
 if(k==9)rgb=vec3(5.,2.19,.46)*(abs(l.x)>.4?1.:.044+.956*smoothstep(8.31,9.61,tm));
 if(k==21)rgb=vec3(4.,1.65,.23)*(.036+.96*smoothstep(8.14,9.11,tm));
 if(k==19)rgb=vec3(3.68,1.064,.216)*(.78+.091*sin(p.z*3.6+tm*3.14)+.065*sin(14.8*p.y))*(.21+.85*smoothstep(.28,.64,texture(tex,p.xy*.028+p.z*.035).r));
 if(k==36)rgb=vec3(3.8,1.78,.21)*(1.+.16*sin(15.*tm));
 if(k==18||k==20||k==13){
  vec2 uv=vec2(p.x+.67*p.y,p.z+.053*p.x);
  vec4 e=texture(tex,uv*1.22);
  vec4 a=texture(tex,uv*vec2(4.4,.39)+.041*e.ba);
  float metal=smoothstep(.27,.766,c.r)*smoothstep(.05,.283,c.g);
  float wood=smoothstep(.06,.18,c.r-c.g)* (1.-metal);
  float wear=smoothstep(.53,.88,a.r*.59+e.g*.41);
  vec3 patina=mix(vec3(.058,.042,.034),vec3(.027,.172,.129),metal);
  al=mix(c*(.45+.74*a.g+.32*e.r),patina,wear*.77);
  al*=1.-wood*(.19+.21*sin(uv.x*183.+e.r*13.));
  N=normalize(N+vec3(e.ba-.5,a.a-.5)*.21);
  float lit=pow(sat(dot(normalize(V+sun),N)),52.)*shade;
  float refl=smoothstep(-.185,.14,reflect(-V,N).z);
  vec3 brass=al*(mix(vec3(.12,.11,.091),vec3(.73,1.01,1.47),refl)*(.52+.45*N.z)+vec3(3.75,1.99,.885)*(lit+lam*shade*.53)+vec3(.931,.602,.231)*rim);
  rgb=mix(al*(outLight+vec3(.264,.093,.031)*sat(.8-N.z)),brass,metal);
  if(p.y<5.)rgb=al*(inLight+vec3(.475,.227,.063))+.58*brass;
 }
 if(k==42){
  float u=c.r*(1.-.59*c.g)*32.;
  float v=c.g*14.;
  float du=clamp(fwidth(u),.02,.72);
  float dv=clamp(fwidth(v),.02,.65);
  vec2 id=floor(vec2(u,v));
  vec4 rain=texture(tex,p.xy*.47+p.z*.068);
  float seed=fract(52.982*fract(dot(id,vec2(.06711056,.00583715))));
  float ridge=sin(6.283*u)*(1.-du);
  float lip=smoothstep(.0,.16+dv,fract(v))*(1.-dv)+dv*.75;
  vec3 tile=mix(vec3(.014,.043,.067),vec3(.034,.169,.151),sat(.43*seed+.64*rain.g));
  vec3 B=normalize(cross(N,vec3(.001,.0001,1.)));
  N=normalize(N+B*ridge*.417+vec3(rain.ba-.5,rain.r-.5)*.22);
  float fres=pow(1.-sat(dot(N,V)),4.);
  float sunGloss=pow(sat(dot(N,normalize(V+sun))),74.)*shade;
  rgb=tile*(.33+.68*lip)*(sky+sunlight*max(0.,dot(N,sun))*shade);
  rgb+=vec3(.09,.217,.302)*(.093+.91*fres)*sat(N.z)*lip+vec3(3.,1.86,1.1)*sunGloss;
 }
 if(k==43){
  vec2 uv=c.rg; float rnd=c.b;
  vec2 q=uv*vec2(4.,8.);
  vec2 d=abs(fract(q+.5)-.5);
  vec2 filt=clamp(fwidth(q),.002,.71);
  vec2 screen=smoothstep(vec2(.027),vec2(.058)+filt*.67,d);
  float lattice=1.-screen.x*screen.y;
  if(uv.y>.696||uv.y<.159){
   float fret=abs(fract(q.x+q.y+.5)-.5);
   lattice=max(lattice,1.-smoothstep(.013,.085+filt.x*.45,fret));
  }
  float glow=exp(-3.78*length((uv-vec2(.22+.58*rnd,.34+.18*rnd))*vec2(.77,1.)));
  float paper=texture(tex,p.xz*3.1+p.y*.571).g;
  vec3 room=mix(vec3(.96,.214,.048),vec3(1.,.565,.243),rnd)*(.39+paper*.42+glow*2.41);
  room*=.09+1.32*smoothstep(.11,.69,rnd);
  rgb=mix(room,vec3(.019,.007,.003),lattice*.87*(1.-.89*filt.y));
 }
 if(k==14)rgb=vec3(3.6,1.34,.27);
 if(k==15)rgb=vec3(.063,.52,.68)*(.51+.49*N.z);
 if(k==12||k==40){
  float t=c.g-tm*.32;
  float x=.28*p.x+c.r*(k==12?.68:.137)+c.b*.27;
  vec4 body=texture(tex,vec2(x*.51,t*.61));
  float u=x+.144*(body.r-.5)+.041*c.g*sin(1.6*c.b+t*16.);
  vec4 f1=texture(tex,vec2(u*1.65,t*.53));
  vec4 f2=texture(tex,vec2(u*4.87,t*1.877));
  vec4 f3=texture(tex,vec2(u*11.92,t*5.18));
  vec4 spray=texture(tex,vec2(u*2.34,t*4.18));
  float water=.39*body.r+.27*f1.g+.19*f2.r+.15*f3.g;
  float edge=abs(c.r);
  float chop=.37*spray.r+.34*f2.g+.29*body.r;
  if(edge>.65+.63*chop+.13*(f3.r-.5))discard;
  if(k==40 && chop-.33*edge<.356)discard;
  if(k==12 && water<.20+c.g*.129+.23*pow(edge,5.))discard;
  float spume=smoothstep(.31,.77,water+.28*c.g+.21*spray.g-.163+.19*edge*edge);
  vec3 ice=mix(vec3(.016,.114,.145),vec3(.167,.394,.441),sat(.72*body.g+.52*f2.r));
  vec3 froth=mix(vec3(.44,.69,.792),vec3(1.88,1.61,1.29),shade*.44+.23*spray.r);
  rgb=mix(ice,froth,spume)*(.5+.72*f1.r+.53*(f3.g-.37));
  rgb+=vec3(.061,.18,.235)*smoothstep(.22,.74,c.g);
  float white=smoothstep(.45,.76,spray.g*.46+f2.r*.21+.33*texture(tex,vec2(p.x*.73+t*.38,t*2.34)).r);
  rgb=mix(rgb,froth,white*.71);
  if(k==40)rgb=mix(rgb,froth,.29);
  rgb+=vec3(1.,.663,.24)*pow(sat(f3.g+.14*f2.r),7.)*shade;
 }
 if(k==41)rgb=vec3(.741,.98,1.13)*(.74+.89*shade);
 if(k==5||k==6||k==11){
  float sh=exp(-sq((p.xy-root.xy+vec2(.0,.16))*vec2(1.56,1.11)));
  float contact=exp(-sq((p.xy-footA.xy-vec2(.0,.083))*vec2(6.,4.)))*sat(1.44-footA.z*5.)+exp(-sq((p.xy-footB.xy-vec2(.0,.083))*vec2(6.,4.)))*sat(1.44-footB.z*5.);
  rgb*=1.-.96*sat(.72*sh+.88*contact)*exp(-abs(p.z)*4.);
 }
 if(k>=30&&k<=33){
  vec3 key=normalize(vec3(-.49,-.466,.91));
  vec3 bounce=normalize(vec3(.63,-.92,-.46));
  float diff=.23+.94*sat(.32+.68*dot(N,key))+.28*sat(dot(N,bounce));
  float belly=smoothstep(.109,.399,c.r);
  vec3 velvet=al*mix(vec3(.423,.73,1.177),vec3(.97,.973,.942),belly);
  rgb=velvet*diff;
  rgb+=vec3(.019,.159,.23)*rim*(1.-belly*.82);
  rgb+=vec3(1.67,.841,.283)*lam*rim;
  rgb+=vec3(.056,.132,.201)*pow(sat(dot(normalize(V+key),N)),65.);
  if(k==33)rgb=al*3.1;
 }
 if(k==37){
  float a=atan(abs(leaf.y),leaf.x);
  float radius=.67+.188*cos(a*6.)+.068*cos(18.*a);
  if(length(leaf)>radius)discard;
  float veins=1.-smoothstep(.012,.057,abs(leaf.y));
  vec3 lit=mix(vec3(.26,.12,.26),vec3(.92,.68,.48),smoothstep(-7.,3.,p.y));
  rgb=(c*(.19+.57*lam+.42*abs(N.z)+veins*.43)+vec3(.17,.045,.008)*rim)*lit;
 }
 if(p.y>6.){
  float glow=pow(sat(dot(-V,sun)),12.);
  float mist=texture(tex,p.xy*.022+tm*.0016).r;
  float fog=1.-exp(-max(dist-9.,0.)*(.0064+glow*.0012)-max(0.,-p.z-1.+mist*5.)*.113);
  vec3 haze=mix(vec3(.117,.316,.473),vec3(.91,.488,.27),glow);
  haze+=vec3(1.,.54,.18)*pow(sat(dot(-V,sun)),126.)*.58;
  float shaft=texture(tex,vec2((p.x+.207*p.y)/max(4.,p.y)*1.28+.08*mist+.001*tm,.37)).r;
  haze+=vec3(.7,.39,.08)*glow*smoothstep(.43,.85,shaft);
  float fogbank=smoothstep(.18,.94,mist)*exp(-.132*abs(p.z+3.4-mist*3.));
  fog=1.-(1.-fog)*(1.-.237*fogbank);
  if(k==10)rgb*=.75;
  if(k==12)rgb+=vec3(.09,.126,.14)*smoothstep(.09,.55,c.g);
  if(k==19)fog*=.39;
  if(k==12||k==40||k==41){
   float m=smoothstep(.036,.32,c.g);
   fog*=.34+.66*m;
   if(k==41)fog*=.47;
  }
  if(k>=30&&k<=33)fog*=.036;
  if(k==12)rgb*=vec3(.802,.898,1.012);
  rgb=mix(rgb,haze,fog);
  if(k<30||k>33)rgb+=vec3(.24,.19,.14)*glow*pow(sat(shaft+.04),3.)*smoothstep(10.,24.,dist);
 }else if(eye.y<0.)rgb=mix(rgb,vec3(.086,.169,.26),.17*(1.-exp(-.12*dist)));
 frag=vec4(max(rgb,vec3(.0)),k<=3?0.:(k>=30&&k<=33?.325:1.));
}
