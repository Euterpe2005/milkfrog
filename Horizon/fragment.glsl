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
 if(k==5||k==10||k==16||k==6){
  vec3 q=l*(k==10?.164:.67);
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
  if(k==5||k==10)al=mix(al,vec3(.052,.114,.027)*(.37+b.r),moss*.84);
  if(k==6){gloss=.68;al*=.85;}
  if(k==5)ao=.59;
 }
 if(k==7||k==8){
  vec2 tc=l.xz+vec2(.29,.54)*l.y;
  vec4 a=texture(tex,tc*.91);
  vec4 b=texture(tex,tc*vec2(4.25,.37)+vec2(.039*a.r,.04));
  vec4 e=texture(tex,tc*6.5);
  if(k==7){
   float lines=.5+.5*sin(515.*tc.x+18.*a.r+11.*b.r);
   al*=.41+1.19*b.r+.37*lines+.54*(e.r-.5);
   al=mix(al,vec3(.12,.095,.07),smoothstep(.64,.88,a.r*.52+b.r*.23+e.g*.25)*.94);
   al*=.4+.6*smoothstep(.02,.38,l.z);
   N=normalize(N+vec3((b.b-.5)*.34,0.,(e.a-.5)*.26));gloss=.13;
  }else{
   float tarnish=smoothstep(.48,.75,.39*a.g+.25*b.g+.36*e.r);
   al=mix(al*.84,vec3(.014,.048,.043),tarnish*.89);
   N=normalize(N+vec3(e.ba-.5,b.g-.5)*.19);
   gloss=1.72-tarnish;
  }
 }
 if(k==11||k==17)al*=.79+.48*texture(tex,p.xy*.68+p.z*.53).g;
 if(k==18||k==20){al*=.79+.35*texture(tex,p.xy+p.z).g;gloss=.37;}
 if(k==1)gloss=.055;
 if(k==2)gloss=.37;
 if(k==3)gloss=.0;
 float shade=1.;
 if(p.y>6.){
  vec3 s=(L*vec4(p+.046*N,1.)).xyz*.5+.5;
  if(all(lessThan(abs(s-.5),vec3(.496))))shade=texture(depthSun,s-vec3(0.,0.,.00047));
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
  rgb+=rim*(.23+outside*.48)*vec3(1.,.75,.33);
  if(k==2)rgb+=vec3(1.,.93,.69)*pow(sat(dot(N,normalize(vec3(-.36,1.,.38)))),157.)*.24;
 }
 if(k==1&&tm<33.49){
  rgb*=vec3(.91,.81,.76)*(.68+.32*sat(.63+N.z*.93+N.x*.45));
  rgb+=vec3(1.,.71,.21)*rim*.13;
  rgb*=.94;
  if(p.y<.0)rgb+=c*vec3(.876,.319,.088)*exp(-1.94*abs(p.z-.837)-1.74*abs(sin((p.y+1.47)*1.93)))*sat(abs(N.x));
  rgb+=vec3(.46,.207,.04)*pow(sat(dot(N,normalize(vec3(-.89,.31,.44)))),6.);
 }
 if(k<=3&&tm>33.49){
  vec3 keyLight=normalize(vec3(.72,.61,.78));
  float key=pow(sat(.46+.54*dot(N,keyLight)),1.7);
  vec3 soft=vec3(.42,.267,.23)+vec3(.77,.67,.42)*key+vec3(.11,.16,.25)*N.z;
  rgb=c*soft+vec3(1.,.68,.28)*rim*.26;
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
 if(k==9)rgb=vec3(5.,2.19,.46)*(abs(l.x)>.4?1.:.044+.956*smoothstep(8.31,9.61,tm));
 if(k==21)rgb=vec3(4.,1.65,.23)*(.036+.96*smoothstep(8.14,9.11,tm));
 if(k==19)rgb=vec3(3.68,1.064,.216)*(.78+.091*sin(p.z*3.6+tm*3.14)+.065*sin(14.8*p.y))*(.21+.85*smoothstep(.28,.64,texture(tex,p.xy*.028+p.z*.035).r));
 if(k==36)rgb=vec3(3.8,1.78,.21)*(1.+.16*sin(15.*tm));
 if(k==18||k==20||k==13){
  float lit=pow(sat(dot(normalize(V+sun),N)),27.)*shade;
  rgb+=al*vec3(2.,.91,.27)*(.084+.497*rim+lit);
  rgb+=vec3(1.,.51,.09)*sat(al.r-.24)*.72;
 }
 if(k==14)rgb=vec3(3.6,1.34,.27);
 if(k==15)rgb=vec3(.063,.52,.68)*(.51+.49*N.z);
 if(k==12){
  float t=c.g-.28*tm;
  float flow=texture(tex,vec2(c.r*3.7,t*.14)).g;
  float foam=texture(tex,vec2(c.r*4.+.032*flow,t*5.7)).r;
  float a=texture(tex,vec2(c.r*.68,t*.44)).r;
  float b=texture(tex,vec2(c.r*2.1+.031*a,t*2.6)).r;
  if(abs(c.r)>.76+.23*b+.13*a+.24*foam)discard;
  rgb=mix(vec3(.066,.235,.28),vec3(1.,1.08,1.15),sat(a*.76+b*.68-.22+c.g*.31))*(.72+.37*shade)*(.26+.63*flow+.91*foam);
 }
 if(k==5||k==6||k==11){
  float sh=exp(-sq((p.xy-root.xy+vec2(.0,.16))*vec2(1.56,1.11)));
  float contact=exp(-sq((p.xy-footA.xy-vec2(.0,.083))*vec2(6.,4.)))*sat(1.44-footA.z*5.)+exp(-sq((p.xy-footB.xy-vec2(.0,.083))*vec2(6.,4.)))*sat(1.44-footB.z*5.);
  rgb*=1.-.96*sat(.72*sh+.88*contact)*exp(-abs(p.z)*4.);
 }
 if(k>=30&&k<=33){
  vec4 micro=texture(tex,vec2(p.x+.24*p.y,p.z-p.y*.3)*.64);
  float light=.28+.69*sat(dot(N,normalize(vec3(-.25,-.22,.95))))+.31*sat(dot(N,normalize(vec3(.38,-.95,-.36))));
  rgb=al*light*(.75+.48*micro.g)*vec3(.49,.78,.96);
  rgb+=vec3(.058,.28,.41)*rim+vec3(1.38,.77,.26)*lam*rim;
  if(k==33)rgb=al*3.7;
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
  float fog=1.-exp(-max(dist-9.,0.)*(.009+glow*.0015)-max(0.,-p.z-1.+mist*5.)*.189);
  vec3 haze=mix(vec3(.117,.316,.473),vec3(.91,.488,.27),glow);
  haze+=vec3(1.,.54,.18)*pow(sat(dot(-V,sun)),126.)*.58;
  float shaft=texture(tex,vec2((p.x+.207*p.y)/max(4.,p.y)*1.28+.08*mist+.001*tm,.37)).r;
  haze+=vec3(.7,.39,.08)*glow*smoothstep(.43,.85,shaft);
  float fogbank=smoothstep(.18,.94,mist)*exp(-.132*abs(p.z+3.4-mist*3.));
  fog=1.-(1.-fog)*(1.-.38*fogbank);
  if(k==10)rgb*=.55;
  if(k==12)rgb+=vec3(.09,.126,.14)*smoothstep(.09,.55,c.g);
  if(k==19)fog*=.39;
  if(k>=30&&k<=33)fog*=.41;
  if(k==12)rgb*=vec3(.59,.85,1.06);
  rgb=mix(rgb,haze,fog);
  rgb+=vec3(.41,.32,.23)*glow*pow(sat(shaft+.04),3.)*smoothstep(10.,24.,dist);
 }else if(eye.y<0.)rgb=mix(rgb,vec3(.086,.169,.26),.17*(1.-exp(-.12*dist)));
 frag=vec4(max(rgb,vec3(.0)),k<=3?0.:1.);
}
