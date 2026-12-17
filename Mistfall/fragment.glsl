#version 430
in vec3 p,n,c,l;
in vec4 lightBake;
flat in int k;in vec2 leaf;
out vec4 frag;
uniform vec3 eye,root,footA,footB;
uniform float tm,clockTime,vista;
uniform int season;
uniform sampler2D tex,mirror,pondLife;
uniform float koiVariant;
uniform sampler3D bounce,vapor,billowTex;
uniform vec3 guide;
uniform mat4 M;
float hash(vec2 x){return fract(52.982*fract(dot(floor(x),vec2(.06711056,.00583715))));}

uniform sampler2DShadow depthSun;
uniform mat4 L;
vec3 sun=normalize(vec3(-.207,1.,.168));
float sat(float f){return clamp(f,0.,1.);}
float sq(vec2 x){return dot(x,x);}
vec3 lamp(vec3 pos,vec3 N,vec3 v,vec3 al,float gloss){
 vec3 a=pos-p;float d=dot(a,a);a=normalize(a);
 float spec=pow(max(0.,dot(normalize(a+v),N)),35.);
 return vec3(1.,.452,.136)*(.057+max(dot(N,a),0.))*(al+spec*gloss)*1.23/(d+.196);
}
void main(){
 gl_SampleMask[0]=-1;
 vec3 V=eye-p;float dist=length(V);V=normalize(V);
 vec3 N=normalize(n);
 if(dot(N,V)<0.)N=-N;
 if(k>=103&&k<=105){
  vec3 d=vec3(l.x*1.12,l.y,l.z)+koiVariant*vec3(.17,.431,.188);
  float marking=texture(vapor,d*.57).r;
  float ink=texture(vapor,d*1.76+.32*marking).r;
  float fringe=texture(vapor,d*7.8).r;
  float lake=smoothstep(.33,.66,.74*marking+.33*ink+.122*fringe);
  vec3 scaleColour=vec3(.964,.833,.526);
  float transparency=.999;
  float silver=.08;
  if(k==103){
   // Alternating rows of pearlescent scales, with an unscaled operculum.
   vec2 s=vec2(c.r*29.,atan(c.g,c.b)*3.819718);
   vec2 site=vec2(s.x+.5*mod(floor(s.y),2.),s.y);
   vec2 z=fract(site)-.5;
   float ridge=abs(z.x+.237-.71*z.y*z.y);
   float aa=clamp(fwidth(ridge),.001,.286);
   float edge=1.-smoothstep(.016,.07+aa,ridge);
   float fleck=.419+.67*texture(tex,floor(site)*.163).r;
   float scales=(1.-smoothstep(.121,.571,aa))*smoothstep(.167,.239,c.r);
   vec3 vermilion=vec3(1.17,.099,.014);
   vec3 ivory=vec3(1.04,1.006,.827);
   float blaze=texture(vapor,d*.341+.019*marking).r;
   float scarlet=smoothstep(.421,.487,.614*blaze+.259*marking+.104*ink+.09*fringe);
   float cheek=length((l.xz-vec2(.313,.058))*vec2(7.2,12.94));
   if(koiVariant<.5){
    scaleColour=mix(ivory,vermilion,max(scarlet,1.-smoothstep(.557,.77,cheek)));
    float coal=smoothstep(.52,.64,.39*marking+.642*ink)*smoothstep(.16,.5,c.r);
    scaleColour=mix(scaleColour,vec3(.012,.027,.036),coal*.76);
   }else if(koiVariant<1.5){
    scaleColour=mix(vec3(1.164,.181,.014),vec3(1.352,.66,.058),lake);
    scaleColour+=vec3(.236,.21,.122)*smoothstep(.334,.713,N.z);
   }else{
    scaleColour=mix(vec3(.041,.061,.078),ivory,smoothstep(.44,.577,.62*blaze+.436*ink));
    scaleColour=mix(scaleColour,vermilion,1.-smoothstep(.197,.97,cheek));
   }
   float tail=smoothstep(.815,1.,c.r);
   scaleColour*=1.-.29*tail;
   scaleColour*=1.+scales*(.362*(fleck-.792)-.317*edge+.27*z.x);
   silver=.061+.21*scales*(edge+.213*fleck);
  }else if(k==104){
   scaleColour=mix(vec3(.686,.217,.038),vec3(1.,.838,.622),c.x*.62+.21*c.g);
   if(koiVariant>1.5)scaleColour=mix(vec3(.067,.104,.187),vec3(.846,.878,.876),c.g*.407+.48*c.x);
   transparency=.96-c.x*c.x*.43-.174*c.y;
  }else{scaleColour=c;silver=.113;}
  vec3 key=normalize(vec3(-.64,.613,.817));
  float shine=pow(sat(dot(normalize(V+key),N)),62.);
  float light=sat(.23+.56*N.z+.32*dot(N,key));
  vec2 ripple=p.xy+clockTime*vec2(.123,.178);
  vec4 warp=texture(tex,ripple*.79);
  float caustic=texture(tex,p.xy*1.17+.134*warp.ba-.038*clockTime).r;
  float strand=1.-smoothstep(.014,.088,abs(caustic+.34*warp.g-.641));
  vec3 bounced=(.628+.371*light)*vec3(.384,.518,.694);
  vec3 pigment=scaleColour*(bounced+vec3(1.06,.74,.441)*light*(.73+.46*lake));
  pigment+=vec3(.681,1.,1.09)*(shine+silver*light*.746+.169*strand*light);
  float depth=max(.001,(2.95-p.z)*1.33);
  frag=vec4(pigment*exp(-depth*vec3(1.76,.946,.682)),transparency*exp(-.486*depth));
  return;
 }
 float outside=smoothstep(-.57,1.45,p.y)+1.-smoothstep(-8.,-5.,p.y);
 float faceLight=smoothstep(9.6,12.6,tm);
 vec3 al=c;
 
 float gloss=.075;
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
 if(k==7||k==8||k==45){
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
  if(all(lessThan(abs(s-.5),vec3(.496)))){
   s.z-=.000093;
   vec2 d=vec2(.76/6144.,.32/6144.);
   shade=.25*(texture(depthSun,s+vec3(d,0.))+texture(depthSun,s-vec3(d,0.))+texture(depthSun,s+vec3(-d.y,d.x,0.))+texture(depthSun,s+vec3(d.y,-d.x,0.)));
  }
 }
 float lam=sat(dot(sun,N)*.82+.12);
 vec3 sky=vec3(.167,.313,.49)*(.59+.41*N.z);
 float fire=0.;
 if(season==0 && p.y>8. && p.y<136. && p.z>-3. && p.z<36.)
  fire=textureLod(bounce,(p+vec3(60.,-8.,4.)+.06*N)/vec3(96.,128.,40.),0.).r;
 vec3 sunlight=vec3(4.9,2.14,.697);
 vec3 outLight=sky+sunlight*lam*shade;
 vec3 inLight=vec3(.056,.135,.244)*(.76+.34*N.z)+vec3(.121,.242,.37)*max(0.,dot(N,normalize(vec3(-.66,-1.,.53))));
 if(k<=3){
  inLight+=vec3(.199,.15,.088)*(.44+.42*N.z);
  outLight+=vec3(.365,.304,.204)*(.58+.38*N.z);
  if(k==1)al*=vec3(1.04,.91,.81);
 }
 if(k==4)al=vec3(.025,.017,.015);
 vec3 rgb=al*mix(inLight,outLight,sat(outside))*ao;
 if(p.y<3.){
  vec3 baseColor=rgb;
  rgb+=lamp(vec3(1.8,-1.09,1.72),N,V,al,gloss)+lamp(vec3(-1.8,-1.09,1.72),N,V,al,gloss);
  float pool=exp(-1.78*abs(abs(p.x)-1.92)-1.8*abs(p.z-.837)-1.83*abs(sin((p.y+1.47)*1.93)));
  rgb+=al*vec3(2.11,.73,.084)*pool;
  rgb+=al*vec3(.036,.59,.81)*exp(-abs(p.z)*2.9-abs(abs(p.x)-1.66)*1.7);
  rgb+=vec3(1.,.68,.29)*al*faceLight*.66*smoothstep(-3.7,0.,p.y);
  rgb=mix(rgb,baseColor,smoothstep(1.,3.,p.y));
 }
 if(k==1||k==2){
  rgb+=rim*(.034+outside*.094)*vec3(1.,.75,.33);
  if(k==2)rgb+=vec3(1.,.93,.69)*pow(sat(dot(N,normalize(vec3(-.36,1.,.38)))),157.)*.24;
 }
 if(k==1&&tm<33.49){
  rgb*=vec3(.936,.839,.78)*(.68+.32*sat(.63+N.z*.93+N.x*.45));
  rgb+=vec3(1.,.71,.21)*rim*.025;
  rgb*=.94;
  rgb+=(1.-smoothstep(-.94,.73,p.y))*c*vec3(.876,.319,.088)*exp(-1.94*abs(p.z-.837)-1.74*abs(sin((p.y+1.47)*1.93)))*sat(abs(N.x));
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
  if(k==2){
   float iris=pow(sat(dot(N,normalize(V+vec3(-.49,.33,.48)))),385.);
   rgb+=vec3(.96,.77,.51)*iris*.75;
  }
 }
 if((k==7||k==8||k==18)&&tm>8.437&&tm<10.91&&abs(l.y)<.45){
  float push=smoothstep(8.62,9.47,tm)*(1.-smoothstep(10.07,10.74,tm));
  float penumbra=exp(-sq((l.xz-vec2(.67,1.507))*vec2(5.53,5.11)));
  float arm=exp(-sq((l.xz-vec2(.351,1.429))*vec2(3.4,4.09)));
  rgb*=1.-min(.789,.683*penumbra+.32*arm)*push;
 }
 if(k==9)rgb=vec3(5.,2.19,.46)*(abs(l.x)>.4?1.:.044+.956*smoothstep(8.31,9.61,tm));
 if(k==21)rgb=vec3(4.,1.65,.23)*(.036+.96*smoothstep(8.14,9.11,tm));
 if(k==19)rgb=vec3(6.8,2.674,.567)*(.78+.091*sin(p.z*3.6+tm*3.14)+.065*sin(14.8*p.y))*(.21+.85*smoothstep(.28,.64,texture(tex,p.xy*.028+p.z*.035).r));
 if(k==36)rgb=vec3(3.8,1.78,.21)*(1.+.16*sin(15.*tm));
 if(k==18||k==20||k==13){
  vec2 uv=vec2(p.x+.67*p.y,p.z+.053*p.x);
  vec4 e=texture(tex,uv*.77);
  vec4 a=texture(tex,uv*vec2(4.4,.39)+.041*e.ba);
  float metal=smoothstep(.27,.766,c.r)*smoothstep(.05,.283,c.g);
  float wood=smoothstep(.06,.18,c.r-c.g)* (1.-metal);
  float wear=smoothstep(.53,.88,a.r*.59+e.g*.41);
  vec3 patina=mix(vec3(.058,.042,.034),vec3(.027,.172,.129),metal);
  al=mix(c*(.45+.74*a.g+.32*e.r),patina,wear*.77);
  float grain=uv.x*94.+e.r*16.+a.r*7.;
  float timber=.79+.123*sin(grain)+.077*sin(grain*3.7);
  al*=mix(1.,timber,wood);
  al*=1.-wood*.25*smoothstep(.55,.73,e.r+.1*a.r);
  N=normalize(N+vec3(e.ba-.5,a.a-.5)*.21);
  float rough=clamp(.23+.34*wear+.18*(a.g-.36),.19,.65);
  float lit=pow(sat(dot(normalize(V+sun),N)),2./(rough*rough))*shade;
  float refl=smoothstep(-.185,.14,reflect(-V,N).z);
  vec3 brass=al*(mix(vec3(.12,.11,.091),vec3(.73,1.01,1.47),refl)*(.52+.45*N.z)+vec3(3.75,1.99,.885)*(lit+lam*shade*.53)+vec3(.931,.602,.231)*rim);
  rgb=mix(al*(outLight+vec3(.139,.057,.018)*sat(.8-N.z)),brass,metal);
  if(p.y>6.){
   vec3 R=reflect(-V,N);
   float fres=pow(1.-abs(dot(N,V)),4.);
   rgb*=mix(.88,.67,metal);
   rgb+=al*vec3(1.04,.66,.26)*metal*(.18+.89*lit+.41*fres)*smoothstep(-.37,.48,R.z);
   rgb+=vec3(.063,.109,.173)*pow(sat(R.z),2.)*(.18+.52*fres)*wood;
   rgb+=vec3(1.0,.381,.101)*(al*1.39+.067+metal*.185)*fire;
  }
  if(p.y<5.)rgb=al*(inLight+vec3(.25,.125,.048))+.32*brass;
 }
 if(k==45||k==8){
  vec3 R=reflect(-V,N);
  float sc=smoothstep(.26,.85,al.r);
  float m=k==45?1.:.65;
  vec3 env=vec3(.083,.148,.232)*smoothstep(-.3,.19,R.z);
  env+=vec3(1.82,.68,.124)*pow(sat(dot(R,normalize(vec3(.51,-.52,.71)))),13.);
  env+=vec3(1.22,.49,.157)*pow(sat(1.-abs(R.z+.28)),12.);
  env+=vec3(.51,.843,1.2)*pow(sat(1.-abs(R.x-.11)),11.)*smoothstep(.0,.46,R.z);
  if(k==45)rgb*=.54;
  rgb=rgb*(.7+.31*sat(1.+N.z))+al*m*env+al*rim*.49;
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
  float enamel=smoothstep(.32,.73,rain.g+.14*rain.r);
  float seam=smoothstep(.0,.08+du,abs(fract(u)-.5));
  tile*=.63+.37*seam+.1*enamel;
  vec3 B=normalize(cross(N,vec3(.001,.0001,1.)));
  N=normalize(N+B*ridge*.417+vec3(rain.ba-.5,rain.r-.5)*.22);
  float fres=pow(1.-sat(dot(N,V)),4.);
  float sunGloss=pow(sat(dot(N,normalize(V+sun))),74.)*shade;
  float copper=smoothstep(.51,.82,.45*rain.r+.31*seed+.31*enamel);
  tile=mix(tile,vec3(.028,.205,.151),.46*copper);
  rgb=tile*(.33+.68*lip)*(sky+sunlight*max(0.,dot(N,sun))*shade);
  rgb+=vec3(.09,.217,.302)*(.093+.91*fres)*sat(N.z)*lip+vec3(2.45,1.63,.79)*sunGloss;
  vec3 R=reflect(-V,N);
  float sheen=pow(sat(dot(R,normalize(vec3(.38,.54,.6)))),6.);
  rgb+=vec3(.134,.237,.295)*(.17+.49*enamel)*sheen*lip;
  rgb+=vec3(.138,.054,.016)*fire*(.48+fres);
  rgb*=.73+.28*smoothstep(.02,.38,c.g)+.12*rain.r;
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
  room*=.026+.906*smoothstep(.185,.82,rnd);
  room*=.57+.43*smoothstep(.0,.18,min(uv.y,1.-uv.y));
  room*=mix(vec3(1.,.71,.53),vec3(.81,1.03,1.11),smoothstep(.18,.84,rnd));
  rgb=mix(room,vec3(.019,.007,.003),lattice*.87*(1.-.89*filt.y));
 }
 if(k==14)rgb=vec3(3.6,1.34,.27);
 if(k==15)rgb=vec3(.063,.52,.68)*(.51+.49*N.z);
 if(k==76){
  // Local cylindrical paper coordinates keep ribs and printed clouds attached.
  vec2 uv=vec2(c.r*2.,c.g+.421);
  vec4 fiber=texture(tex,uv*vec2(4.,1.3)+c.b);
  float phase=uv.y*102.+.11*fiber.r;
  float rib=.5+.5*cos(phase);
  float bamboo=smoothstep(.46,.51,abs(fract(c.r*8.)-.5));
  float band=1.-smoothstep(.002,.026+fwidth(c.g),abs(abs(c.g)-.324));
  float center=1.-smoothstep(.09,.427,abs(c.g));
  float dye=.45+.47*sin(c.b*52.+cos(l.x));
  vec3 pigment=mix(vec3(.97,.138,.017),vec3(1.,.539,.124),dye);
  if(season==4)               pigment=mix(vec3(1.,.29,.041),vec3(1.,.594,.154),dye);
  float offset=uv.y+.066*cos(uv.x*11.+c.b*14.)+.045*cos(uv.x*17.);
  float vines=1.-smoothstep(.006,.024+fwidth(offset),abs(fract(offset*3.1)-.5));
  float paper=(.81+.39*fiber.g)*(.83+.16*rib+.13*fiber.r)*(1.-.28*bamboo-.49*band-.146*vines);
  float warmth=.981+.018*sin(clockTime*4.23+7.61*c.b)+.009*sin(clockTime*11.41+6.31*c.b);
  vec3 glaze=vec3(.59,.193,.024)*band*(.19+.63*rim);
  rgb=pigment*paper*warmth*(.93+2.69*center*(.53+.47*abs(dot(N,V))))+glaze;
  rgb*=.76+.25*smoothstep(.32,.41,.54-c.g*c.g);
  if(season==2&&dist<34.){
   // Red-lacquer printing and gold dust on the inner paper skin.
   float visible=1.-smoothstep(8.,23.,dist);
   vec2 xy=vec2(fract(c.r*4.+c.b+.17)-.5,c.g*1.16);
   float ds=max(.003,min(.061,fwidth(c.g)*.6));
   float reed=.358*xy.x-.097+.071*sin(xy.x*5.6+c.b*1.91);
   float pen=(1.-smoothstep(.003,.014+ds,abs(xy.y-reed)))*(1.-smoothstep(.3,.48,abs(xy.x)));
   float gild=0.;
   float blossom=0.;
   for(int b=0;b<3;b++){
    float petal=float(b);
    float x0=petal*.284-.29;
    float y0=.358*x0-.097+.071*sin(x0*5.6+c.b*1.91);
    float hand=b==1?-1.:1.;
    vec2 v=xy-vec2(x0,y0);
    float twig=abs(v.y-v.x*1.37*hand);
    pen=max(pen,(1.-smoothstep(.002,.009+ds,twig))*smoothstep(-.027,.018,v.x)*(1.-smoothstep(.086,.117,v.x)));
    vec2 q=v-vec2(.093,.129*hand);
    float radius=length(q);
    float angle=atan(q.y,q.x)+4.71*c.b;
    float shape=.055+.015*cos(angle*5.+.7*petal);
    float ink=(1.-smoothstep(shape-ds,shape+ds,radius));
    blossom=max(blossom,ink*(.91+.08*cos(angle*5.)));
    gild=max(gild,ink*(1.-smoothstep(.014,.021+ds,radius)));
   }
   float trace=abs(fract((abs(c.g)+.008*sin(47.*xy.x))/.051)-.5);
   float ribbon=(1.-smoothstep(.027,.097+ds,trace))*smoothstep(.263,.317,abs(c.g));
   vec3 silk=rgb*(1.-.133*center)*(.917+.163*fiber.g);
   silk*=1.-pen*.779;
   silk=mix(silk,mix(vec3(.691,.031,.014),vec3(1.62,.717,.166),1.-dye),blossom*.891);
   silk+=vec3(1.27,.781,.164)*(gild+.479*ribbon);
   rgb=mix(rgb,silk,visible);
  }

 }
 if(k==77){
  vec2 xy=vec2(c.r*12.,c.g);
  vec4 marks=texture(tex,xy*vec2(.37,2.7));
  vec4 grit=texture(tex,xy*vec2(1.4,9.1));
  float lobe=.5+.5*cos(xy.x*6.283);
  float twist=sin(32.*xy.y+1.97*lobe);
  float arc=abs(fract(1.38*lobe+11.7*xy.y+.18*twist)-.5);
  float line=1.-smoothstep(.014,.053+fwidth(arc),arc);
  float age=smoothstep(.523,.815,marks.g*.68+.57*grit.r+.054*lobe+.023*twist);
  float core=smoothstep(.163,.201,c.g)*(1.-smoothstep(.428,.46,c.g));
  vec3 tint=mix(vec3(.467,.206,.049),vec3(.016,.122,.108),core);
  tint=mix(tint,vec3(.92,.487,.094),line*.76);
  tint=mix(tint,vec3(.024,.105,.076),age*.88);
  float rough=.15+.29*age+.15*grit.r;
  vec3 b=normalize(cross(N,vec3(.0001,.00001,1.)));
  vec3 n1=normalize(N+b*(.167*sin(6.283*xy.x)+.071*twist)+vec3(marks.ba-.5,grit.a-.5)*.21);
  vec3 R=reflect(-V,n1);
  float skyR=smoothstep(-.35,.66,R.z);
  vec3 hemi=mix(vec3(.149,.108,.071),vec3(.71,.831,1.04),skyR);
  vec3 gold=vec3(3.81,1.97,.682)*pow(sat(dot(n1,normalize(sun+V))),1.31/(rough*rough))*shade;
  vec3 window=vec3(1.53,.644,.128)*pow(sat(1.-abs(R.z+.179)),9.)*(.47+.53*cos(atan(R.y,R.x)*23.));
  rgb=tint*(hemi+(.35+.65*lobe)*(vec3(.39,.27,.187)+sunlight*lam*shade*.71)+gold+window+rim*.45);
  rgb*=.68+.31*marks.r+.31*grit.g;
 }
 if(k==78){
  // Fine granite, worn treads and a damp band along the foot of the rail.
  vec2 st=l.xy+vec2(.21,.83)*l.z;
  vec4 dry=texture(tex,st*vec2(.56,1.39));
  vec4 grit=texture(tex,st*vec2(4.1,7.83));
  float wet=smoothstep(.28,.76,.64*dry.r+.46*dry.g+.213*grit.g);
  float tread=fract((p.y-7.)/.333);
  float foot=1.-smoothstep(.47,2.67,abs(p.x));
  float border=smoothstep(2.28,2.424,abs(p.x));
  float edge=1.-smoothstep(.0,.076+fwidth(tread),abs(tread-.053));
  vec3 base=c*(.69+.53*dry.r+.47*grit.g+.17*grit.r)*(.63+.37*foot);
  base*=1.-.41*wet;
  vec3 norm=normalize(N+vec3(grit.ba-.5,dry.g-.5)*.119);
  vec3 refl=reflect(-V,norm);
  vec3 stone=base*(vec3(.27,.404,.51)+vec3(.27,.193,.117)*sat(N.z)+sunlight*lam*shade*.43);
  float lampY=floor((p.y-7.)/2.997+.5)*2.997+7.;
  vec3 bulb=vec3(2.73*sign(p.x),lampY,4.567+.352*(lampY-10.));
  vec3 rel=bulb-p;
  float warm=sat(dot(norm,normalize(rel)))/(1.+dot(rel,rel));
  float flare=pow(sat(dot(refl,normalize(rel))),23.)*wet;
  float highlight=pow(sat(dot(refl,sun)),39.);
  rgb=stone+vec3(.071,.119,.15)*wet*(.19+.81*rim)*sat(norm.z);
  rgb+=vec3(1.,.482,.119)*(.913*warm+.42*flare+.71*highlight)*(.49+.66*dry.g);
  rgb+=vec3(.094,.079,.06)*edge*(.33+.61*dry.g);
  rgb=mix(rgb,rgb*vec3(.46,.65,.69),.74*border);
 }
 if(k==75){
  vec2 st=vec2(l.x+.031*sin(l.y*2.8),l.y+1.54*clockTime);
  vec4 swirl=texture(tex,st*vec2(.24,.107));
  vec4 rip=texture(tex,st*vec2(1.61,.836)+.034*swirl.ba);
  vec3 Nw=normalize(vec3((swirl.ba-.5)*.54+(rip.ba-.5)*.31,1.));
  vec3 R=reflect(-V,Nw);
  float white=smoothstep(.497,.88,.46*swirl.r+.41*rip.g+.38*c.g);
  float sparkle=pow(sat(dot(sun,R)),77.)*shade;
  vec3 dark=mix(vec3(.008,.106,.124),vec3(.215,.309,.363),sat(.82*rim+.46*R.z));
  rgb=mix(dark,vec3(.73,.981,1.16)*(.43+.69*rip.r),white)+vec3(3.8,1.87,.75)*sparkle;
 }
 if(k==12||k==40){
  float drop=mod(c.g,2.);
  float spray=float(k==40);
  // The mesh height varies quadratically with flight time. Advection therefore
  // accelerates in world space while the lateral structure stays at the lip.
  float lane=.63*p.x+c.b*.18+c.r*mix(.47,.035,spray);
  float duration=max(1.9,floor(c.g*.5)*.1);
  float phase=drop-clockTime/duration;
  float breakup=smoothstep(.13,.88,drop);
  float swirl=texture(vapor,vec3(l.x*.218,c.b*.192,phase*1.07)).r-.5;
  lane+=swirl*breakup*.39;
  vec3 adv=vec3(p.x*.093,phase*.68,c.b*.095);
  float turbulent=texture(vapor,adv).r;
  float boil=texture(vapor,adv*2.741).r;
  float froth=texture(vapor,adv*5.913).r;
  vec4 ribbon=texture(tex,vec2(lane*.56,phase*.34));
  float drift=(.049+drop*.12)*(ribbon.r-.5)+.026*drop*sin(lane*11.+phase*21.);
  float u=lane+drift+.158*(turbulent-.5)+.051*(boil-.5);
  vec4 jet=texture(tex,vec2(u*2.08,phase*.61));
  vec4 fil=texture(tex,vec2(u*6.21,phase*1.24));
  vec4 churn=texture(tex,vec2(u*.89,phase*3.78));
  vec4 lace=texture(tex,vec2(u*3.59+.07*churn.g,phase*7.4));
  float sheet=.41*ribbon.g+.28*jet.g+.18*fil.r+.13*churn.r;
  sheet+=.27*(turbulent-.5)+.12*(boil-.5);
  float torn=smoothstep(.081,.63,drop);
  float edge=abs(c.r);
  float split=.58*churn.r+.28*jet.r+.14*lace.g;
  if(sheet<.189+.148*torn+.186*pow(edge,3.)+.083*spray-.084*split+.11*(froth-.5))discard;
  if(spray>.5 && split+.25*boil<.567+.162*edge)discard;
  float vel=smoothstep(.018,.32,drop);
  float depthFlow=texture(tex,vec2(.43*l.x+c.b*.029,l.y*.036)).g;
  float aeration=smoothstep(.267,.804,sheet+.107*vel+.081*torn+.21*(churn.g-.4)+.076*edge+.129*(boil-.49)-.187*depthFlow);
  vec3 Nw=normalize(N+vec3(.79*(jet.b-.5),.31*(fil.a-.5),.18*(churn.b-.5)));
  float reflection=pow(1.-abs(dot(V,Nw)),3.);
  float glint=pow(sat(dot(reflect(-V,Nw),sun)),42.);
  float scatter=pow(sat(dot(-V,sun)),5.);
  vec3 clear=mix(vec3(.006,.058,.071),vec3(.054,.253,.286),sat(.16+.79*ribbon.r+.46*reflection));
  float side=sat(.43+.43*dot(Nw,normalize(vec3(-.74,-.24,.79)))+.3*(ribbon.g-.41));
  vec3 white=mix(vec3(.216,.361,.421),vec3(.812,1.027,1.09),side);
  white+=vec3(1.34,.77,.39)*shade*(.082+.26*scatter+.178*sat(Nw.z));
  float pocket=smoothstep(.12,.66,drop)*smoothstep(.31,.73,turbulent);
  rgb=mix(clear,white,max(aeration*(.82+.18*boil),spray*.53));
  rgb*=mix(vec3(.79,.91,.93),vec3(1.05,1.,.89),sat(.14+pocket+.33*churn.r));
  rgb*=.52+.61*jet.r+.39*fil.g+.21*(lace.r-.5)+.41*(boil-.5);
  rgb+=vec3(.77,.886,.933)*smoothstep(.53,.846,.56*froth+.34*boil+.23*lace.r)*(.72+.36*shade);
  rgb+=vec3(.32,.47,.57)*reflection*(1.-aeration)+vec3(3.6,2.11,.97)*glint*shade;
  rgb+=vec3(.42,.51,.54)*smoothstep(.52,.785,.42*churn.g+.34*lace.g+.24*fil.r)*(.68+.53*vel);
  // Carve runs of clear water inside the aerated sheet. A fine, stretching
  // lace of foam stays aligned with the free-falling material.
  vec4 tail=texture(tex,vec2(u*8.76+.014*boil,phase*.587));
  float axis=smoothstep(.277,.647,.47*jet.g+.33*tail.r+.23*fil.g);
  float breaking=pow(sat(.327*swirl+.89*turbulent+.288*boil),2.);
  rgb*=.64+.36*axis+.28*breaking;
  vec4 scud=texture(tex,vec2(lane*3.68+.134*boil,phase*4.13));
  rgb+=vec3(.296,.39,.423)*smoothstep(.393,.764,.71*scud.r+.48*tail.g)*(.42+.56*breaking);
  rgb+=vec3(.076,.138,.151)*(1.-vel)*smoothstep(.32,.73,churn.g);
  rgb=mix(rgb,rgb*vec3(1.211,1.043,.846),sat(.541*shade*scatter));
  // Break the curtain into aerated packets. Phase parameterises free
  // fall, so material stretches rather than translating down the wall.
  vec3 stream=vec3(.331*l.x+.016*c.b,.138*l.y+.071*c.b,phase*1.22);
  vec4 cells=textureLod(billowTex,stream,0.);
  float plume=dot(cells-vec4(.42),vec4(.43,.32,.17,.08));
  float tug=texture(vapor,stream*.653+.133*swirl).r-.5;
  float curls=texture(vapor,stream*1.872+.197*tug).r-.5;
  float foamMass=smoothstep(.091,.627,.57*sheet+.25*torn+.12*vel+.87*plume+.534*tug+.227*curls+.061*boil-.26*depthFlow);
  float braid=.45*tail.r+.34*fil.r+.21*texture(tex,vec2(.871*p.x+.022*c.b,phase*1.9)).g;
  float bright=edge*.11+smoothstep(.403,.678,braid+.176*plume+.196*curls);
  vec3 foam=mix(vec3(.163,.299,.355),vec3(.84,1.01,1.073),sat(.153+.64*bright+.57*foamMass+.341*plume));
  foam*=.71+.46*boil+.29*curls+.27*(fil.r-.5);
  float skylight=.24+.76*sat(.67+.47*Nw.z+.163*tug);
  vec3 transmitted=mix(vec3(.009,.049,.071),vec3(.096,.258,.257),sat(.17+.71*braid+.37*plume));
  transmitted+=vec3(.059,.197,.295)*(.33+reflection)*(.42+.76*fil.g);
  transmitted+=vec3(.391,.221,.128)*side*scatter;
  foam*=skylight+vec3(1.,.71,.327)*shade*(.146+.36*scatter+.128*pow(sat(Nw.z),2.));
  vec3 curd=mix(transmitted,foam,sat(.018+.74*foamMass+.16*bright+.216*spray));
  curd+=vec3(1.61,.83,.49)*glint*shade+vec3(.104,.141,.166)*pocket;
  vec3 sheetPhase=vec3(l.x*.52+.08*swirl,l.y*.223+c.b*.013,phase*2.1);
  vec4 churnField=textureLod(billowTex,sheetPhase,.0);
  float eddy=dot(churnField-.43,vec4(.48,.36,.264,.123));
  float streak=smoothstep(.29,.694,.32*jet.g+.32*tail.r+.36*fil.r+.29*eddy);
  float lip=smoothstep(.011,.159,drop);
  float rivulet=smoothstep(.07,.76,.33*curls+.61*tug+.64*eddy+.54*bright+.16*lip);
  curd=mix(curd,transmitted*(.61+.41*streak),.42*(1.-streak)*(.621+.24*rivulet));
  curd*=.71+.23*streak+.19*rivulet;
  curd+=vec3(.267,.342,.369)*smoothstep(.285,.73,eddy+.39*rivulet)*(.48+.57*lip);
  rgb=mix(rgb,curd,.816);
  rgb*=.86+.25*smoothstep(-.211,.231,tug+.83*plume);
  // Shallow amber light penetrates the crest and attenuates in the foam.
  // The thin edges pick up the sky. Retain dark gaps between heavier runs.
  float lipScatter=exp(-7.43*drop)*sat(.19+.74*Nw.z+.193*streak)*shade;
  float largeFolds=textureLod(vapor,vec3(u*.46+.053*tug,c.b*.037,phase*1.71),0.).r;
  float narrowWave=sin(8.73*u+3.3*largeFolds+4.32*churn.g);
  float fracture=smoothstep(.34,.734,.313*rivulet+.413*largeFolds+.21*fil.g+.17*narrowWave);
  rgb*=.893+.217*fracture+.093*reflection;
  rgb+=vec3(.411,.173,.041)*lipScatter*(.59+.66*fracture);
  rgb+=vec3(.137,.256,.279)*smoothstep(.419,.839,.51*foamMass+.4*largeFolds+.2*fil.r)*(.253+.75*reflection);
  // Film thickness, aerated beads and the thin sheet between separate runs.
  // Coordinates follow the water along its parabolic path, with a faster
  // sheared outer layer and slower pockets of froth entrained in the flow.
  float falloff=smoothstep(13.,38.,dist);
  vec3 waterUVW=vec3(.43*l.x+.052*c.b,.101*l.y+.014*c.b,phase*2.04);
  float inrush=texture(vapor,waterUVW*.644).r-.5;
  vec4 knots=textureLod(billowTex,waterUVW+vec3(.128*tug,.104*inrush,.11*plume),0.);
  float cap=dot(knots-.43,vec4(.539,.364,.28,.142));
  vec3 surf=vec3(.973*l.x+.011*swirl+.076*inrush,.368*l.y+.021*c.b,phase*5.67);
  vec4 fineCells=textureLod(billowTex,surf+vec3(.051*cap,.014*curls,.047*boil),0.);
  float floc=dot(fineCells-.43,vec4(.387,.31,.16,.137));
  vec4 thread=texture(tex,vec2(l.x*2.961+.13*c.b+.046*eddy+.246*inrush,phase*1.09));
  float shadowRuns=dot(thread.rg,vec2(.689,.311));
  float pockets=smoothstep(.163,.764,.21+cap+.59*floc+.21*boil+.43*curls+.241*vel);
  float aerated=sat(.073+.26*foamMass+.43*pockets+.25*streak+.17*lip+.44*spray);
  float glass=sat(.396+.169*reflection+.52*streak-.48*cap);
  vec3 sprayNorm=normalize(Nw+vec3(.43*(thread.ba-.5),.64*(shadowRuns-.46))+
                            vec3(.34*(fineCells.g-.48),.21*floc,.198*cap));
  float skyRefl=sat(.318+.74*reflect(-V,sprayNorm).z);
  float spec=pow(sat(dot(sprayNorm,normalize(vec3(-.451,.316,.69)+V))),69.);
  float bounceLight=sat(.412+.469*sprayNorm.z-.23*sprayNorm.x+.123*plume);
  vec3 brightSky=vec3(.34,.741,.971)*skyRefl;
  vec3 waterTint=mix(vec3(.003,.061,.086),vec3(.057,.248,.234),glass);
  waterTint+=brightSky*(.14+.42*reflection)+vec3(.033,.184,.238)*sat(.62+cap-.16*torn);
  float scum=smoothstep(.16,.742,cap+.54*floc+.42*shadowRuns+.31*inrush+.12);
  vec3 milk=mix(vec3(.335,.551,.635),vec3(1.311,1.414,1.487),sat(.34+.17*bounceLight+.639*scum));
  milk*=.53+.442*bounceLight+.28*sat(boil)+.366*floc;
  milk+=vec3(.863,.528,.21)*shade*(.047+.17*scatter+.24*lipScatter);
  vec3 sea=mix(waterTint,milk,pow(aerated,1.55));
  sea*=.483+.723*shadowRuns+.326*inrush+.281*floc+.221*scum;
  sea+=vec3(.826,1.06,1.09)*pow(scum,2.7)*(.49+.31*vel);
  sea+=vec3(1.83,1.231,.912)*spec*(1.-.47*aerated);
  sea+=vec3(.27,.532,.466)*smoothstep(.037,.274,pockets)*sat(floc+.37)*reflection;
  float blend=(1.-falloff)*.671+.174;
  rgb=mix(rgb,sea,blend);
  // A falling ribbon drains through its own edge, leaving a fine wet fringe.
  float hem=smoothstep(.56,1.,edge);
  float membrane=.617+.18*smoothstep(.0,.58,drop)+.114*spray+.085*(.5-floc);
  float beads=.42*lace.g+.35*fil.r+.23*jet.g;
  float feather=smoothstep(.45,.94,edge);
  rgb*=.837+.294*beads+.19*cap+.131*plume;
  rgb=mix(rgb,waterTint*(.51+.82*shadowRuns),(.04+.29*feather)*(1.-smoothstep(.192,.69,beads+.51*floc)));
  rgb+=vec3(.603,.701,.746)*smoothstep(.526,.791,beads+.34*floc+.31*cap)*(.19+.52*feather);
  float erosion=.53*cap+.34*floc+.242*tug+.341*shadowRuns+.567;
  float density=erosion-membrane*hem+.51*(beads-.5)+.14*(froth-.5);
  if(density<.022 && hem>.217)discard;
  if(density<.214 && hem>.23)gl_SampleMask[0]=0x5555;
  if(k==40){
   rgb*=.813+.281*bright;
   if(edge+.51*foamMass>1.2)gl_SampleMask[0]=0x5555;
  }
 }
 if(k==95){
  float fall=smoothstep(.012,.28,c.r);
  float facing=sat(dot(-V,sun));
  rgb=mix(vec3(.117,.234,.32),vec3(.84,.97,1.13),.26+.73*c.g);
  rgb+=shade*vec3(1.49,.77,.41)*pow(facing,6.);
  rgb*=.61+.421*fall;
  if(c.b<.00056)discard;
  rgb*=.87;
 }
 if(k==41){
  rgb=mix(vec3(.092,.187,.24),vec3(.801,.944,1.039),.24+.76*c.b*c.b)+vec3(.783,.471,.242)*shade*pow(sat(.59+.31*c.g),3.);
  if(c.r<.42)gl_SampleMask[0]=0x5555;
 }
 if(k==5||k==6||k==11){
  float sh=exp(-sq((p.xy-root.xy+vec2(.0,.16))*vec2(1.56,1.11)));
  float contact=exp(-sq((p.xy-footA.xy-vec2(.0,.083))*vec2(6.,4.)))*sat(1.44-footA.z*5.)+exp(-sq((p.xy-footB.xy-vec2(.0,.083))*vec2(6.,4.)))*sat(1.44-footB.z*5.);
  rgb*=1.-.96*sat(.72*sh+.88*contact)*exp(-abs(p.z)*4.);
 }
 if(k>=30&&k<=33){
  // Object-locked pigmentation remains on the hide as the whale bends.
  vec3 loc=vec3(l.x,.91*l.y,l.z);
  float blotch=texture(vapor,loc*vec3(.028,.067,.085)).r;
  float marbling=texture(vapor,loc*vec3(.138,.267,.339)+vec3(.019*blotch)).r;
  vec2 st=vec2(l.x+.083*l.y,l.y*.71+l.z);
  vec4 a=texture(tex,st*vec2(.169,.373)+.038*marbling);
  vec4 b=texture(tex,st*vec2(.787,1.37)+a.ba*.062);
  vec4 g=texture(tex,st*vec2(3.,6.));
  float belly=smoothstep(.117,.38,c.r+.14*(marbling-.5));
  float map=sat(.57*blotch+.32*marbling+.37*(a.r-.5)+.18*(b.g-.38));
  vec3 dark=mix(vec3(.01,.024,.038),vec3(.063,.158,.18),smoothstep(.25,.84,map));
  vec3 skin=mix(dark,vec3(.48,.564,.522)*(.79+.36*marbling),belly);
  if(k==32)skin*=.77+.41*marbling;
  float spot=smoothstep(.652,.81,.44*b.g+.34*g.g+.22*a.g);
  float scar=1.-smoothstep(.002,.068,abs(a.g+.153*(b.r-.5)-.501));
  skin+=mix(vec3(.043,.098,.109),vec3(.12,.178,.17),map)*(spot*.84+scar*.209);
  skin*=.72+.364*a.g+.183*b.r+.139*(g.r-.5);
  if(k==31)skin=c;
  N=normalize(N+vec3(.78*b.ba+.22*g.ba-.5,g.r-.5)*.073);
  vec3 R=reflect(-V,N);
  vec3 key=normalize(vec3(.13,-.43,.91));
  float wrap=sat(.34+.66*dot(N,key));
  vec3 upper=vec3(.268,.425,.617)*(.54+.46*N.z);
  vec3 lower=vec3(.221,.195,.184)*(.64-.36*N.z);
  float fresnel=.03+.97*pow(1.-sat(dot(V,N)),4.);
  float limb=sat(1.-fresnel*.72);
  float sunAlign=sat(dot(sun,N));
  float glossN=.46+.81*a.g+.29*marbling;
  rgb=skin*(upper+lower+vec3(.554,.663,.732)*wrap+vec3(1.51,.83,.376)*sunAlign)*limb;
  rgb+=fresnel*mix(vec3(.045,.118,.182),vec3(.322,.412,.544),sat(N.z+.28));
  rgb+=vec3(2.3,1.04,.39)*pow(sat(dot(N,sun)+.144),2.)*rim;
  rgb+=vec3(.094,.181,.241)*pow(sat(dot(R,key)),26.)*glossN;
  rgb+=vec3(1.34,.791,.334)*pow(sat(dot(R,sun)),64.);
  // Warm edge through the thin fin tips, long sky reflections on wet skin.
  float angle=pow(1.-sat(dot(N,V)),2.74);
  float sunEdge=smoothstep(-.19,.63,dot(N,sun));
  float fineSpots=smoothstep(.53,.73,b.g*.64+.36*g.g);
  vec3 reflected=texture(vapor,.035*l+vec3(.41,.08,.521)).rrr;
  float warm=smoothstep(-.1,1.,N.z)*sunEdge;
  rgb+=angle*sunEdge*vec3(1.09,.572,.229)*(.66+.34*a.g);
  rgb+=vec3(.098,.143,.169)*smoothstep(.07,.93,R.z)*(.38+.62*reflected)*(.33+.6*angle);
  rgb+=vec3(.15,.096,.064)*warm*(.18+.92*fineSpots);
  rgb+=vec3(.46,.268,.128)*pow(abs(dot(N,sun)),2.)*smoothstep(2.4,4.4,abs(l.y))*(.37+.57*b.g);
  if(k==31){
   rgb=c*(vec3(.38,.451,.52)+vec3(.52,.641,.82)*wrap+.22*marbling);
   rgb+=vec3(.057,.098,.119)*pow(sat(dot(R,key)),24.);
   float iris=smoothstep(.1,.154,c.r)*(1.-smoothstep(.116,.15,c.g));
   rgb+=vec3(.55,.217,.037)*iris*sat(.43+.82*dot(N,V));
   rgb+=vec3(.73,.78,.81)*pow(sat(dot(N,normalize(V+vec3(.36,-.58,.84)))),233.)*smoothstep(.009,.073,c.r);
  }
  if(k==33)rgb=c*(.41+.31*wrap+.16*marbling+.19*rim)+vec3(.093,.157,.19)*pow(sat(N.z),3.);
 }
 if(k==82||k==83){
  float u=c.r,r=c.g;
  vec2 st=vec2(u,r);
  vec4 scales=texture(tex,st*vec2(4.63,2.19));
  float edge=smoothstep(.817,.984,r);
  float dust=.79+.26*scales.g+.21*scales.r;
  float amber=sin(3.141593*sat(r))*(.47+.54*sat(dot(N,V)));
  vec3 silk=mix(vec3(1.44,.431,.031),vec3(4.34,2.13,.61),amber);
  float wisp=sin(11.*u+1.26*r);
  silk*=.86+.104*wisp+.078*sin(u*94.+17.*r);
  float radius=length((st-vec2(k==82?.526:.476,.749))*vec2(1.41,1.));
  float ocellus=1.-smoothstep(.098,.119,radius);
  float halo=1.-smoothstep(.009,.019,abs(radius-.089));
  vec3 eyelet=mix(vec3(.104,.091,.038),vec3(.746,.247,.023),smoothstep(.034,.067,radius));
  eyelet+=vec3(.661,.813,.646)*(1.-smoothstep(.016,.04,radius));
  silk=mix(silk,eyelet,.89*ocellus)+halo*vec3(1.1,.808,.26);
  vec3 border=mix(vec3(.197,.077,.019),vec3(.923,.382,.079),smoothstep(.034,.26,abs(fract(u*10.)-.5)));
  rgb=mix(silk,border,edge*.917)*dust;
  rgb*=.979+.021*sin(9.1*tm);
 }
 if(k==84){
  rgb=c*(vec3(.539,.446,.335)+vec3(1.146,.86,.52)*sat(N.z+.26));
  rgb+=vec3(.46,.271,.063)*rim+.109*c;
 }
 if(k==85)rgb=c*vec3(3.1,2.57,1.29);
 if(k==86){
  vec2 uv=leaf;
  float angle=atan(abs(uv.x),uv.y+.00001);
  float r=length(uv);
  float a=abs(angle-.65*clamp(round(angle/.65),0.,3.))*r;
  float antialias=clamp(fwidth(uv.x)+fwidth(uv.y),.002,.49);
  float midrib=(1.-smoothstep(.003,.011+.4*antialias,a))*.008/(.008+antialias);
  float vein=1.-smoothstep(.001,.011+antialias,abs(fract(16.*r-9.*a)-.5)*.064);
  float freckle=texture(tex,l.xy*3.47+l.z*.97).r;
  float chlorophyll=texture(tex,uv*.46+l.z*.26).g;
  float gold=smoothstep(.48,.73,chlorophyll+.29*freckle-.18*r);
  vec3 pigment=mix(c,c*vec3(1.07,2.01,1.39),gold*.52);
  pigment*=.67+.36*freckle+.235*vein+.53*midrib+.13*r;
  float soft=sat(dot(-N,sun));
  float back=sat(dot(-V,sun));
  float glow=shade*(.1+.91*soft)*(.37+.98*pow(back,3.));
  float sunGleam=pow(sat(dot(N,normalize(V+sun))),53.)*shade;
  vec3 ambient=vec3(.225,.32,.47)*(.41+.8*abs(N.z));
  vec3 outer=pigment*(ambient+vec3(2.67,1.73,.86)*(.52*lam*shade+glow))+vec3(1.,.716,.37)*sunGleam*.47;
  outer+=vec3(.06,.039,.017)*pow(1.-abs(dot(N,V)),4.)*(.26+.77*shade);
  rgb=mix(rgb*.81,outer,smoothstep(-5.,3.,p.y));
 }
 if(k==87||k==88){
  float bark=texture(tex,p.xy*2.3+p.z*.13).r;
  rgb*=.41+.71*bark+.42*texture(tex,p.xz*3.34).g;
  rgb+=vec3(.046,.021,.013)*rim*shade;
 }
 if(k==37){
  float a=atan(abs(leaf.y),leaf.x);
  float radius=.67+.188*cos(a*6.)+.068*cos(18.*a);
  if(length(leaf)>radius)discard;
  float veins=1.-smoothstep(.012,.057,abs(leaf.y));
  vec3 lit=mix(vec3(.26,.12,.26),vec3(.92,.68,.48),smoothstep(-7.,3.,p.y));
  rgb=(c*(.19+.57*lam+.42*abs(N.z)+veins*.43)+vec3(.17,.045,.008)*rim)*lit;
 }
 if(k==52){
  vec2 st=p.xy*vec2(.53,1.32);
  vec4 a=texture(tex,st+vec2(.045,-.057)*clockTime,season==3?1.53:.44);
  vec4 b=texture(tex,st*2.51+vec2(-.043,.078)*clockTime,season==3?.963:.39);
  vec4 pt=M*vec4(p,1.);
  // Dispersion for long gravity waves, short capillaries and expanding drop rings.
  vec2 slope=vec2(0.);
  for(int j=0;j<4;j++){
   float k0=4.2*exp2(float(j)*1.16);
   vec2 dir=vec2(cos(float(j)*2.16+.37),sin(float(j)*2.16+.37));
   float omega=sqrt(9.81*k0+.000073*k0*k0);
   slope+=.021*dir*cos(dot(p.xy,dir)*k0-omega*clockTime+.82*a.r);
  }
  if(season==3){
   vec2 v=p.xy-vec2(.19,21.);
   float d=length(v);
   float age=mod(clockTime,3.1);
   float pulse=d-age*.82;
   slope+=.069*v/max(.02,d)*cos(pulse*32.)*exp(-13.*pulse*pulse-1.03*age)*smoothstep(.13,.57,d);
  }
    if(season==3){
     float age=clockTime-70.226;
     float wake=max(.0,age);
     vec2 gap=p.xy-vec2(-1.647,32.472);
     float ring=length(gap);
     float travel=ring-.826*wake+.034*(a.g-.5)+.017*(b.g-.5);
     float pulse=exp(-16.*travel*travel-1.06*wake)*smoothstep(.0,.14,age);
     slope+=.103*gap/max(.017,ring)*cos(38.*travel)*pulse;
     vec2 wobble=p.xy-vec2(-1.688+.368*(clockTime-70.16),32.371+.228*sin((clockTime-70.16)*1.03+.287));
     float feather=exp(-6.7*dot(wobble,wobble))*exp(-.99*abs(age));
     slope+=.067*feather*wobble*cos(45.*length(wobble));
    }
  vec2 uv=.5+.5*pt.xy/pt.w+(.017*(a.ba-.5)+.011*(b.ba-.5)+.168*slope)*vec2(.43,1.);
  vec3 env=textureLod(mirror,uv,.72).rgb;
  vec3 h=normalize(sun+V);
  vec3 bump=normalize(vec3((a.ba-.5)*.146+.108*(b.ba-.5)+slope,1.));
  float spec=pow(sat(dot(h,bump)),391.);
  if(season==2||season==3){
   h=normalize(normalize(vec3(-.185,1.,.289))+V);
   spec=.47*pow(sat(dot(h,bump)),389.);
  }
  vec3 deep=season==3?vec3(.009,.143,.124):vec3(.011,.152,.179);
  float shelf=.37+.62*a.g+.26*b.g;
  rgb=mix(deep*shelf,env,.31+.55*rim)+vec3(5.4,2.27,.56)*spec;
    if(season==3){
     float age=clockTime-70.226;
     vec2 stillUV=.5+.5*pt.xy/pt.w;
     vec2 surfaceWarp=(.064*slope+.0037*(a.ba-.5)+.0018*(b.ba-.5))*vec2(.73,1.13);
     vec4 under=texture(pondLife,stillUV+surfaceWarp);
     float opacity=under.a*sat(.947-.664*rim+.083*(a.r-.51));
     rgb=mix(rgb,under.rgb*vec3(1.38,1.126,1.014)+vec3(.061,.294,.274)*shelf*.17+env*.156,opacity);
     float ripple=length(p.xy-vec2(-1.647,32.472))-.826*age+.034*(a.g-.5)+.017*(b.g-.5);
     float crest=exp(-.93*max(age,.0)-27.*ripple*ripple)*smoothstep(.02,.16,age);
     float breaking=pow(.5+.5*sin(38.*ripple+.5*b.r),7.3)*smoothstep(.34,.71,a.r*.77+.31*b.r);
     rgb+=vec3(.41,.814,.96)*crest*breaking*.098;
     rgb*=1.-.14*crest*(.37+.63*a.g)*cos(38.*ripple);
     float t0=clockTime-70.16;
     vec2 candle1=vec2(-2.863,32.71)+vec2(.028,.023)*sin(vec2(1.63,1.13)*t0+24.74329); 
     vec2 candle2=vec2(-1.009,31.863)+vec2(.028,.023)*sin(vec2(1.63,1.13)*t0+31.698);
     float rq=min(sq(p.xy-candle1),sq(p.xy-candle2));
     rgb+=vec3(.94,.368,.067)*.0046/(rq+.014)*(.347+.79*a.g+.379*b.g);
     rgb+=vec3(.019,.077,.036)*smoothstep(.21,.717,.61*a.r+.434*b.g)*(1.-opacity);
     rgb+=vec3(.771,.483,.214)*pow(sat(dot(normalize(vec3(.363,-.38,.878)),reflect(-V,bump))),133.)*.276;
    }
  if(season==2)rgb+=vec3(.051,.043,.164)*(.26+.74*b.r)*(1.-rim);
 }
 if(k==60){
  vec2 st=vec2(c.r*.5+.5,c.g);
  float silk=step(1.,c.b);
  float grade=fract(c.b);
  vec4 weave=texture(tex,st*vec2(1.43,1.11)+.81*grade);
  vec4 threads=texture(tex,st*vec2(5.3,6.7));
  vec2 panel=st*vec2(9.,7.);
  float lip=abs(fract(panel.y+.5)-.5);
  float seam=abs(fract(panel.x+.5)-.5);
  float join=1.-smoothstep(.008,.03+fwidth(panel.x),seam);
  float shadow=.47+.53*smoothstep(.0,.111+fwidth(panel.y),lip);
  vec3 poppy=mix(vec3(.291,.031,.019),vec3(.639,.064,.026),.26+.71*weave.g+.51*grade);
  vec3 apricot=mix(vec3(.718,.249,.073),vec3(.921,.589,.233),.21+.68*weave.r);
  vec3 cloth=mix(poppy,apricot,silk);
  float edge=abs(c.r);
  float band=1.-smoothstep(.012,.024+fwidth(edge),abs(edge-.919));
  float border=smoothstep(.911,.97,edge);
  vec2 uv=vec2((st.x-.59)*1.02,(st.y-.59)*1.61);
  float angle=atan(uv.y,uv.x);
  float d=length(uv);
  float ring=1.-smoothstep(.0021,.0076+fwidth(d),abs(d-.188));
  float emblem=1.-smoothstep(.003,.008+fwidth(d),abs(d-.116-.027*cos(7.*angle)));
  float dew=1.-smoothstep(.003,.009+fwidth(d),abs(d-.049));
  float draw=max(max(band,ring),max(emblem,dew));
  cloth=mix(cloth,vec3(.971,.512,.115),draw*(.77-.24*silk));
  cloth*=mix(1.,.33,border)*(.97-.27*join)*shadow;
  float wind=sin(3.14159*panel.y);
  vec3 normal=normalize(N+vec3(threads.ba-.5,sin(6.283*panel.y))*vec3(.16,.19,.11));
  float back=pow(sat(dot(-V,sun)),2.);
  float transmit=smoothstep(-.15,.763,abs(dot(normal,sun)));
  vec3 ambient=vec3(.36,.313,.346)*(.84+.16*rim);
  vec3 direct=vec3(1.53,.968,.531)*(.25+.75*transmit)*(.23+.73*shade);
  rgb=cloth*(ambient+direct+vec3(1.71,.717,.298)*back*(.58+.39*shade));
  rgb*=.57+.31*weave.g+.13*threads.g+.11*wind*wind+.28*weave.r+.15*threads.r;
  rgb+=vec3(.157,.071,.024)*rim*back;
 }
 if(k==81){
  vec2 uv=vec2(c.r*1.51,c.g*19.);
  vec4 grain=texture(tex,uv*vec2(.68,.38));
  vec4 knot=texture(tex,uv*vec2(.13,.56)+grain.ga*.071);
  float line=abs(fract(uv.y+.5)-.5);
  float plank=1.-smoothstep(.003,.051+fwidth(uv.y),line);
  float rimShade=smoothstep(.005,.154,c.g);
  float grainLine=.5+.5*sin(uv.y*39.+17.*grain.r+6.*knot.g);
  float dry=smoothstep(.006,.093,c.g+.062*(grain.r-.5));
  vec3 oak=mix(vec3(.071,.026,.022),vec3(.326,.097,.041),(.59*grain.r+.38*grainLine)*dry);
  oak*=1.-.61*plank;
  vec3 sheen=reflect(-V,normalize(N+vec3(grain.ba-.5,knot.a-.5)*.21));
  vec3 wet=vec3(.122,.206,.248)*smoothstep(-.39,1.,sheen.z)*(.82-.61*dry+.31*rim);
  rgb=oak*(vec3(.47,.453,.54)+sunlight*lam*shade*.81)+wet;
  rgb+=vec3(.15,.066,.011)*pow(sat(dot(sheen,sun)),19.)*shade;
  rgb+=vec3(1.,.471,.117)*.61*exp(-abs(.741-abs(c.r))*22.)*rimShade;
 }
 if(k==61){
  float flicker=.96+.033*sin(clockTime*5.1+c.r)+.03*sin(clockTime*9.2+c.b);
  rgb=mix(vec3(.97,.14,.014),vec3(5.62,2.19,.38),pow(c.g,2.))*flicker;
  rgb*=.6+.4*abs(dot(N,V));
  rgb*=mix(vec3(1.13,.36,.22),vec3(1.,1.06,1.14),smoothstep(-.68,.41,sin(7.*c.r)));
 }
 if(k==79){
  // Lotus tepals. Pigment collects along branching vascular bundles and
  // at the curled lip. The cup remains translucent in the lunar skylight.
  float t=sat(c.r),w=c.g,b=sat(c.b);
  float seed=b*13.73;
  float rel=sin(3.14159*t);
  vec4 stain=texture(tex,vec2(w*.281+t*.031,t*.373)+vec2(seed,.63*b));
  vec4 pulp=texture(tex,vec2(w*1.107,t*.489)+stain.rg*.072+b);
  vec4 speckle=texture(tex,l.xy*3.194+l.z*.75);
  float sweep=w*(.811+.189*t)+.061*sin(t*3.03+w*2.69+seed)*rel+.009*(stain.r-.5);
  float fan=sweep*9.28+.413*stain.g+.09*pulp.g;
  float stripe=abs(fract(fan)-.5);
  float forks=abs(fract(2.31*fan+.81*t+.39*stain.r)-.5);
  float fade=1.-smoothstep(.2,.77,fwidth(fan));
  float veins=(1.-smoothstep(.002,.057+fwidth(fan),stripe))*fade;
  float capillary=(1.-smoothstep(.0,.099+fwidth(fan),forks))*fade;
  float fold=sin(6.283185*fan)*fade;
  float flesh=smoothstep(.08,.9,t);
  float fluted=smoothstep(.71,.994,abs(w))*rel;
  float lip=smoothstep(.801,.991,t)+.227*fluted;
  float dye=smoothstep(.439,1.126,t+.159*w*w+.257*(stain.r-.5)+.17*(pulp.g-.48));
  dye=sat(dye+.063*veins+.019*capillary+.091*lip+.061*(speckle.g-.51));
  vec3 ivory=mix(vec3(.61,.269,.152),vec3(1.186,.923,.766),smoothstep(.0,.39,t));
  vec3 rose=mix(vec3(1.07,.092,.217),vec3(1.289,.283,.313),.54+.46*sin(seed));
  vec3 tissue=mix(ivory,rose,dye);
  tissue*=.931+.107*stain.g+.082*(pulp.r-.45)+.092*speckle.r-.053*veins;
  vec3 rib=normalize(vec3(l.xy-vec2(.19,21.),.00001));
  vec3 transverse=normalize(cross(rib,vec3(0.,0.,1.)));
  vec3 nm=normalize(N+transverse*(.041*fold+.17*(pulp.b-.5))+.098*(speckle.bga-.5));
  vec3 Lunar=normalize(vec3(-.38,.77,.49));
  float sky=sat(.39+.61*nm.z);
  float diffuse=sat(.35+.65*dot(nm,Lunar));
  float through=pow(sat(dot(Lunar,-V)),2.)*sat(.59-.41*dot(nm,Lunar));
  float satin=pow(1.-sat(abs(dot(nm,V))),2.4);
  float gloss=pow(abs(dot(nm,normalize(V+Lunar))),42.);
  vec3 ambient=vec3(.223,.291,.491)*(.42+.76*sky);
  vec3 direct=vec3(1.14,.93,.904)*diffuse*(.431+.569*shade);
  rgb=tissue*(ambient+direct)*(.44+.54*flesh+.092*b);
  rgb+=tissue*vec3(.764,.221,.162)*through*(.226+.79*flesh);
  rgb+=tissue*vec3(.392,.102,.117)*(.36+.64*t)*(.42+.75*lip);
  rgb+=vec3(.277,.331,.426)*gloss*(.37+.63*shade)+vec3(.169,.144,.211)*satin*t;
  // Pollen reflects in the innermost petals. Thin veins transmit less red.
  float nearCup=exp(-3.12*t)*(.321+.68*b);
  rgb+=vec3(.45,.182,.042)*nearCup*(.71+.41*stain.g);
  rgb+=vec3(.248,.125,.062)*smoothstep(.0,.5,b)*exp(-3.*abs(t-.442));
  rgb*=1.-.036*capillary-.019*veins;
  float pollen=smoothstep(.731,.871,speckle.r+.16*pulp.g);
  rgb+=vec3(.278,.167,.012)*pollen*nearCup;
 }
 if(k==79&&c.b>1.55){
  float fold=pow(sat(.5+.5*cos(c.g*23.+.31*sin(c.g*5.))),1.28);
  vec3 wax=mix(vec3(.384,.082,.047),vec3(1.367,.412,.229),sat(.76*c.r+.18*fold));
  rgb=wax*(.681+.184*fold+.173*sat(N.z));
 }
 if(k==110){
  float edge=pow(1.-sat(abs(dot(V,N))),4.);
  vec3 env=reflect(-V,N);
  vec3 hit=refract(-V,N,.75019);
  float pearl=pow(sat(dot(env,normalize(vec3(-.31,.53,.791)))),42.);
  float sheen=pow(sat(dot(env,normalize(vec3(.43,-.61,.753)))),77.);
  float glass=sat(.518+.437*dot(hit,normalize(vec3(.017,.814,-.582))));
  vec3 transmitted=c*(.69*glass+.233)*vec3(.88,.727,.976);
  vec3 sky=mix(vec3(.038,.096,.067),vec3(.71,.842,1.17),sat(.491+.49*env.z));
  rgb=mix(transmitted,sky,.167+.813*edge);
  rgb+=vec3(8.15,7.47,6.36)*pearl+vec3(2.23,1.94,1.13)*sheen;
  rgb+=vec3(.476,.42,.33)*pow(sat(dot(env,normalize(vec3(.31,-.47,-.92)))),7.);
 }
 if(k==109){
  // Oiled paper backlit from the ceramic bowl beneath the wick.
  float fibre=texture(tex,l.xy*5.37+l.z*.73).r;
  float lit=smoothstep(2.973,3.161,l.z);
  float sparkle=pow(sat(.57+.43*dot(N,V)),4.);
  rgb=c*(.34+.47*fibre+.56*abs(N.z)+lit*.74);
  rgb+=vec3(1.37,.514,.072)*lit*(.23+.47*rim+.36*sparkle);
  rgb+=vec3(.076,.042,.022)*smoothstep(.52,.71,fibre);
 }
 if(k==80){
  float phi=c.r,t=c.g;
  vec2 xy=l.xy+vec2(l.z*.76,0.);
  vec4 cells=texture(tex,xy*2.43);
  vec4 patchwork=texture(tex,xy*.41);
  float branch=fract(phi*3.97887+.5+.067*(cells.r-.5))-.5;
  float a=abs(branch);
  float rib=(1.-smoothstep(.003,.034+fwidth(a),a))*(1.-smoothstep(.18,.67,fwidth(a)));
  float fork=14.76*t-1.96*a*t+.18*cells.g+.275*patchwork.r;
  float line=abs(fract(fork)-.5);
  float folds=(1.-smoothstep(.0,.044+fwidth(fork),line))*(1.-smoothstep(.19,.68,fwidth(fork)));
  float sheen=.5+.5*cos(6.283*branch);
  vec3 nm=normalize(N+vec3(cells.ba-.5,cells.r-.5)*.181+vec3(sin(phi),-cos(phi),0.)*.147*(sheen-.39));
  vec3 Vmoon=normalize(vec3(-.38,.77,.49));
  float wax=pow(sat(dot(reflect(-V,nm),Vmoon)),12.);
  float worn=smoothstep(.91,1.041,t+.19*(cells.r-.47));
  vec3 green=mix(vec3(.014,.059,.041),vec3(.104,.306,.106),sat(.27*t+.74*patchwork.g+.321*(cells.g-.5)));
  green=mix(green,vec3(.189,.221,.039),.48*worn);
  rgb=green*(.31+.69*sat(nm.z)+.12*folds)*(.37+.34*cells.g+.29*t+.39*patchwork.r);
  rgb*=vec3(.816,.968,1.13)*(.53+.57*shade);
  rgb+=vec3(.147,.167,.042)*(.37*rib+.116*folds)*(.47+.53*t);
  rgb+=vec3(.016,.074,.097)*rim+vec3(.23,.347,.541)*wax*(.49+.79*cells.g);
 }
 if(k==67||k==68||k==69){
  float vein=texture(tex,p.xy*2.31+p.z).r;
  float trans=pow(sat(dot(-V,sun)),3.);
  rgb=c*(vec3(.22,.3,.42)+vec3(.98,.58,.37)*(.26+.74*abs(dot(N,sun)))*(.42+.58*shade)+vec3(.57,.32,.13)*trans)*(.82+.37*vein);
  rgb+=vec3(1.,.68,.44)*(.17*rim+.66*pow(abs(dot(N,normalize(V+sun))),53.))*shade;
 }
 if(k==63||k==64){
  vec4 bloom=texture(tex,p.xy*1.54+p.z*.56);
  if(k==63&&bloom.r+.23*bloom.g<.477)discard;
  if(k==63 && p.z>4.87){
   vec3 bpos=p*vec3(.47,.5,.42);
   float twig=texture(vapor,bpos*.28).r;
   float florets=texture(vapor,bpos).r;
   float gaps=.52*twig+.35*florets+.13*bloom.g;
   if(gaps<.394+.076*rim)discard;
   bloom.r=clamp(.21+.78*florets+.37*twig-.26,.0,1.);
   bloom.g=clamp(.6+1.84*(florets-.48),.0,1.);
  }
  rgb=(k==63?c:vec3(.87,.409,.384))*(vec3(.19,.271,.41)+vec3(.973,.46,.363)*(.26+.74*abs(N.z))*(.69+.37*shade));
  rgb*=.58+.93*bloom.r+.42*bloom.g;
  if(k==63 && p.z>4.87){
   float val=smoothstep(.11,.96,bloom.g);
   rgb*=mix(vec3(.39,.42,.59),vec3(.94,1.09,1.17),val);
   rgb+=vec3(.26,.18,.14)*val*val*sat(N.z+.15);
  }
  if(k==64){
   float age=fract(c.r+clockTime*.106);
   rgb*=1.03+.49*sin(c.g+age*23.);
   if(age<.023||age>.976)discard;
  }
 }
 if(k>=96&&k<=100){
  vec3 lamp=vec3(0.,73.,15.6)-p;
  float r=length(lamp);
  float lunar=smoothstep(.037,.163,c.b)*smoothstep(.043,.37,c.b-c.r);
  vec2 polar=vec2(atan(l.z,l.x*cos(.21+.68*float(k-96))+l.y*sin(.21+.68*float(k-96))),r);
  vec4 stain=texture(tex,vec2(polar.x*2.8648,r*.92));
  vec4 engraving=texture(tex,vec2(polar.x*9.8676,r*11.));
  float scale=texture(vapor,l*.212).r;
  float tarnish=smoothstep(.44,.824,.536*stain.g+.26*engraving.r+.3*scale);
  float brush=.81+.18*engraving.g+.16*stain.r;
  vec3 metal=mix(c*brush,vec3(.024,.153,.156),tarnish*.786*(1.-lunar));
  vec3 Nm=normalize(N+.107*vec3(engraving.ba-.5,scale-.5));
  vec3 reflected=reflect(-V,Nm);
  vec3 toLamp=lamp/r;
  float incidence=sat(dot(Nm,toLamp));
  float lit=sat(.16+.84*dot(Nm,sun));
  float sky=sat(.45+.57*reflected.z);
  float aureole=pow(sat(dot(toLamp,reflected)),3.+.54*r*r);
  float env=pow(sat(dot(sun,reflected)),37.);
  float panel=pow(sat(dot(reflected,normalize(vec3(.712,-.538,.69)))),32.);
  float rough=.47+.53*engraving.b;
  rgb=metal*(vec3(.103,.166,.247)+vec3(.194,.323,.463)*sky+vec3(1.73,1.012,.447)*lit*shade);
  rgb+=metal*vec3(1.84,1.02,.377)*smoothstep(-.193,.93,dot(Nm,toLamp))*min(1.5,24./(r*r));
  rgb+=mix(metal,vec3(1.,.558,.194),.36)*rough*(aureole*2.76+env*2.27);
  rgb+=vec3(.421,.722,.934)*(.29+.88*lunar)*(panel+.57*pow(rim,3.))*rough;
  rgb+=vec3(.027,.273,.317)*lunar*sat(.39+.52*scale+.47*rim);
 }
 if(k==65){
  vec3 ray=normalize(l);
  vec3 s=ray*.107+vec3(.314,.28,.412);
  float swirl=texture(vapor,s*.196+vec3(.0,-.001*clockTime,.0)).r;
  vec3 curl=s+vec3(.048*swirl,-.03*swirl,.044*swirl+.003*clockTime);
  float spot=texture(vapor,curl*.63).r;
  float strand=texture(vapor,curl*1.42).r;
  float pores=texture(vapor,curl*3.427).r;
  float veil=smoothstep(.174,.79,.31*swirl+.36*spot+.24*strand+.09*pores);
  float seam=sin(38.*swirl+14.*spot+4.*strand)*.5+.5;
  float outer=pow(sat(dot(N,V)),.476);
  vec3 flame=mix(vec3(1.72,.373,.054),vec3(6.77,2.892,.735),.116+.81*veil);
  rgb=flame*(.41+.62*outer)*(.72+.173*pores+.16*seam)+vec3(1.84,.766,.147)*pow(1.-outer,7.);
    // Convective cells on the face of the sun. The faculae move with
    // the hot strata, while the cooler limb retains a distinct outline.
    vec3 drift=ray*.222+vec3(.237,.13,.49);
    drift+=vec3(.0057,-.0046,.0031)*clockTime;
    float hot=texture(vapor,drift+.036*strand).r;
    float thread=texture(vapor,drift*3.47+.173*hot).r;
    float flux=texture(vapor,drift*9.24+.17*thread).r;
    float cells=dot(textureLod(billowTex,drift*1.91+.137*hot,0.),vec4(.46,.27,.18,.09));
    float curls=smoothstep(.34,.696,.347*spot+.29*hot+.22*thread+.113*flux+.127*cells);
    float ridge=1.-smoothstep(.017,.094,abs(cells+.182*thread-.526));
    vec3 live=mix(vec3(.941,.122,.012),vec3(4.9,2.29,.311),curls);
    live+=vec3(1.12,.44,.069)*ridge*(.29+.71*curls);
    live*=.63+.51*outer+.174*flux;
    rgb=mix(rgb,live,.831);
    rgb+=vec3(2.09,1.19,.252)*pow(sat(1.-dot(N,V)),4.);

 }
 if(k==66){
  float pore=texture(tex,p.xy*3.1+p.z).g;
  rgb=c*(.52+.47*pore+.48*abs(N.z))+vec3(.061,.086,.096)*rim;
  rgb+=vec3(.19,.27,.39)*pow(sat(dot(reflect(-V,N),normalize(vec3(-.185,1.,.289)))),36.);
 }
 if(k==71||k==72){
  if(k==72&&c.r>.2)gl_SampleMask[0]=0x5555;
  vec3 wingTint=mix(vec3(.053,.671,.527),vec3(.469,.163,.68),.5+.5*sin(8.1*dot(N,V)+61.*l.x));
  rgb=c*(.51+.71*rim)+vec3(.61,.871,.96)*pow(abs(dot(N,normalize(V+sun))),16.);
  if(k==72)rgb+=wingTint*(.26+.27*rim)*smoothstep(.01,.06,abs(l.y));
 }
 if(k==70){
  // A curved water surface magnifies the leaf pigment immediately below it.
  vec3 R=reflect(-V,N);
  vec3 inside=refract(-V,N,.75019);
  float cosine=sat(abs(dot(V,N)));
  float edge=.0204+.9796*pow(1.-cosine,5.);
  vec3 ray=l+.032*inside;
  vec4 pigment=texture(tex,ray.xy*2.43+vec2(ray.z*.76,0.));
  float ridge=.5+.5*cos(112.*ray.x-47.*ray.y+3.1*pigment.g);
  vec3 base=mix(vec3(.009,.048,.023),vec3(.127,.284,.091),sat(pigment.g*.84+.211*ridge));
  vec3 env=mix(vec3(.009,.024,.035),vec3(.226,.548,1.041),smoothstep(.19,.627,R.z));
  env+=vec3(.438,.132,.227)*smoothstep(.28,.92,dot(R,normalize(vec3(.19,21.,3.87)-l)));
  rgb=mix(.68*base,env,sat(.16+.791*edge));
  rgb+=vec3(.337,.727,.436)*pow(sat(dot(R,normalize(vec3(.37,-.13,-.883)))),8.);
  rgb+=vec3(.108,.183,.217)*pow(1.-cosine,1.71);
  rgb+=vec3(6.7,6.9,7.53)*pow(sat(dot(R,normalize(vec3(-.34,.53,.78)))),61.);
  rgb+=vec3(2.13,1.84,1.15)*pow(sat(dot(R,normalize(vec3(.06,-.66,.78)))),110.);
 }
 if(k==69&&season==3&&c.r>.55){
  vec4 pollen=texture(tex,6.18*l.xy+2.48*l.z);
  float wax=pow(sat(dot(N,normalize(V+vec3(-.38,.77,.49)))),19.);
  float facing=sat(.29+.71*dot(N,normalize(vec3(-.45,.13,.88))));
  rgb*=.684+.647*pollen.r;
  rgb+=vec3(1.16,.491,.017)*(.046+.39*facing+.317*rim)*(.57+.81*pollen.g);
  rgb+=vec3(.786,.504,.111)*wax;
 }
 if(k==49){
  float dye=round(fract(c.b)*10.);
  vec3 hue=dye<1.5?vec3(.571,.62,.655):dye<2.5?vec3(.261,.251,.236):dye<3.5?vec3(.017,.026,.033):dye<4.5?vec3(.632,.031,.013):vec3(.319,.186,.042);
  float soft=sat(.43+.41*dot(N,sun));
  float shaft=sat(dot(-V,sun));
  rgb=hue*(vec3(.134,.198,.251)*(.43+.61*abs(N.z))+vec3(.874,.539,.267)*soft*shade);
  rgb+=vec3(.384,.193,.029)*rim*pow(shaft,5.)*shade;
 }
 if(k==50){
  float a=smoothstep(.58,1.87,dist)*(1.-smoothstep(4.4,9.,dist));
  if(a<.04)discard;
  rgb=mix(vec3(.039,.072,.088),vec3(1.0,.529,.18),c.g)*a*(.86+.65*sin(tm*2.+c.r))*1.41;
 }
 if(k==73||k==74){
  vec4 wax=texture(tex,l.xz*2.48+l.y*.63);
  if(k==73 && wax.g*.64+.36*wax.r<.336+.103*rim)discard;
  float beam=smoothstep(-.89,.7,dot(N,sun))*(.37+.63*shade);
  float tilt=sat(.5+.5*N.z);
  float gold=pow(sat(dot(-V,sun)),3.);
  rgb=c*(.53+.83*wax.r)*(vec3(.17,.31,.37)+vec3(.97,.86,.37)*tilt+vec3(1.97,.973,.21)*beam);
  rgb+=vec3(.192,.116,.028)*(.28+.72*gold)*beam*sat(.25+.72*tilt)*(.28+.72*wax.g);
  rgb+=vec3(.087,.162,.213)*pow(sat(dot(N,normalize(vec3(-.42,.617,.83)+V))),34.)*(.21+.79*shade);
  if(k==74)rgb=mix(rgb,rgb*vec3(.91,1.08,1.19)+vec3(.008,.016,.023)*rim,.76);
 }
 if(k==47){
  vec2 uv=(p.xz+p.y*.47);
  vec4 q=texture(tex,uv*1.37);
  vec4 detail=texture(tex,uv*4.7);
  if(q.g*.47+detail.g*.27+.26*q.r<.337+.094*rim)discard;
  rgb=al*(.11+q.g*.94+detail.r*.86)*(vec3(.113,.239,.262)+vec3(.57,.35,.085)*sat(N.z)+vec3(1.86,1.11,.21)*shade*lam);
 }
 if(k>=106 && k<=108){
  vec3 center=l.x< -1.93?vec3(-2.863,32.71,3.044):vec3(-1.009,31.863,3.041);
  float flutter=.98+.041*cos(clockTime*5.162+center.x)+.016*sin(11.3*clockTime);
  if(k==106){
   float hot=.024/(.0033+sq(l.xy-center.xy));
   rgb=c*(.37+.73*sat(N.z)+hot*flutter*vec3(.949,.764,.472))+.12*vec3(.413,.09,.02)*rim;
  }else if(k==107){
   rgb=vec3(18.37,7.91,2.83)*flutter;
  }else{
   vec4 v=texture(tex,l.xy*23.);
   rgb=c*vec3(1.092,.773,.86)*(.74+.361*v.r)*(.58+.397*sat(N.z));
   rgb+=vec3(.31,.261,.336)*pow(sat(dot(N,normalize(vec3(.33,.01,.93)))),21.);
  }
 }
 if(k==101||k==102){
  // A common light field ties the wooded crowns to the cut limestone.
  vec3 st=vec3(l.x+.315*l.y,l.z+.216*l.x,l.y+.439*l.z);
  float branch=texture(vapor,st*.332).r;
  vec4 leaves=texture(tex,st.xy*1.906+.058*branch);
  float spread=texture(tex,st.zy*4.262+.061*leaves.g).r;
  float needles=sat(.39*leaves.g+.41*spread+.47*branch-.13);
  float freq=clamp(fwidth(st.x)+fwidth(st.y),.0,.41);
  float border=1.-sat(dot(V,N));
  if(k==101 && needles+.79*freq<.134+.216*border)discard;
  vec3 Nm=normalize(N+vec3(leaves.a-.5,leaves.b-.5,spread-.5)*.78);
  float back=pow(sat(-dot(V,sun)),5.);
  float top=sat(.413+.621*Nm.z+.348*(branch-.5));
  float sunlit=shade*sat(dot(Nm,sun)+.34);
  vec3 leafLight=vec3(.096,.177,.273)+vec3(.38,.622,.762)*top;
  leafLight+=vec3(1.43,.913,.36)*sunlit+vec3(1.,.691,.31)*top*back*border;
  rgb=c*leafLight*(.348+.91*needles);
  if(k==101)rgb+=vec3(.259,.147,.033)*smoothstep(.47,.896,needles)*sunlit*pow(sat(border),1.5);
 }
 if(k==54||k==10){
  // A broad, slightly tilted bedding plane with broken ledges, wet
  // channels and smaller chips; no single vertical UV projection.
  vec3 q=p*vec3(.147,.147,.223);
  float strata=texture(vapor,q*.214).r;
  vec3 scale=pow(abs(N),vec3(2.1));scale/=dot(scale,vec3(1.));
  vec3 st=p+vec3(.744,.232,.492)*(strata-.46);
  vec4 blocks=texture(tex,st.yz*vec2(.363,.176))*scale.x
             +texture(tex,st.xz*vec2(.347,.19))*scale.y
             +texture(tex,st.xy*.314)*scale.z;
  vec3 v=st+vec3(.061*blocks.a,.176*blocks.b,.131*blocks.g);
  vec4 chips=texture(tex,v.yz*vec2(1.156,.903))*scale.x
            +texture(tex,v.xz*vec2(1.269,.749))*scale.y
            +texture(tex,v.xy*1.421)*scale.z;
  vec3 Nm=normalize(N+.704*vec3(blocks.ba-.5,blocks.r-.5)+.501*vec3(chips.ba-.5,chips.g-.5));
  float strataPhase=st.z*1.35+st.x*.157-st.y*.188+1.8*strata+.625*blocks.r+.16*chips.g;
  float ledge=smoothstep(.151,.66,.448*blocks.r+.454*chips.g+.281*strata-.076);
  float bed=abs(fract(strataPhase)-.5);
  float line=(1.-smoothstep(.017,.072+fwidth(strataPhase)*.67,bed))*(1.-smoothstep(.264,.853,fwidth(strataPhase)));
  float seam=abs(blocks.g+.36*chips.g+.17*strata-.832);
  float cleave=1.-smoothstep(.002,.047+fwidth(seam)*.361,seam);
  float stain=texture(vapor,q*vec3(1.17,1.23,.126)).r;
  float rain=smoothstep(.34,.724,.714*stain+.364*blocks.a);
  float ledgeGreen=smoothstep(.36,.788,.54*Nm.z+.18*stain+.28*chips.g+.416*strata-.196);
  float up=sat(.246+.604*Nm.z+.239*(blocks.g-.45));
  vec3 granite=mix(vec3(.031,.046,.079),vec3(.193,.191,.166),sat(.67*ledge+.336*chips.r+.193*(strata-.5)));
  granite*=.63+.464*chips.g+.38*blocks.r-.267*cleave-.191*line-.274*rain;
  vec3 living=mix(vec3(.006,.041,.043),vec3(.111,.161,.042),sat(.26+.49*blocks.r+.51*chips.r-.237*rain));
  vec3 diffuse=mix(granite,living*(.498+.68*chips.r),.93*ledgeGreen);
  float glow=pow(sat(dot(reflect(-V,Nm),normalize(vec3(-.363,.56,.735)))),17.);
  float key=sat(dot(Nm,sun)+.132)*shade;
  vec3 fill=vec3(.18,.291,.49)+vec3(.344,.458,.671)*up;
  fill+=vec3(1.941,1.373,.741)*key;
  vec3 rockLight=diffuse*fill+vec3(.173,.226,.316)*rain*glow;
  rgb=mix(rgb,rockLight,k==10?.627:.833);
 }

 if(k==5||k==10||k==44||k==16){
  vec2 st=vec2(p.x+.385*p.y,p.z+.16*p.x);
  vec4 coarse=texture(tex,st*.341);vec4 fine=texture(tex,st*2.33);
  vec3 R=reflect(-V,N);
  rgb*=.43+.71*coarse.g+.54*fine.g;
  rgb+=vec3(.051,.104,.139)*smoothstep(.51,.71,coarse.r+.24*(fine.r-.5))*pow(sat(R.z),3.);
  if(k==5)rgb+=vec3(.036,.114,.168)*pow(sat(dot(R,normalize(vec3(.51,.691,.53)))),9.)*fine.r;
 }
 if(k==6&&(tm<6.5||tm>=10.35&&tm<15.74)){
  vec4 stone=texture(tex,p.xy*.57);vec4 micro=texture(tex,p.xy*2.45);
  float wet=smoothstep(.32,.65,stone.r+.29*(micro.g-.44));
  vec4 pt=M*vec4(p.xy,.0,1.);
  vec2 st=.5+.5*pt.xy/pt.w+vec2(.014,.041)*(micro.ba-.5)*(.95-wet*.61);
  vec3 refl=textureLod(mirror,st,2.31-1.73*wet).rgb;
  rgb=mix(rgb*.71+refl*(.064+.31*wet)*(.45+.55*rim),rgb,smoothstep(14.71,15.67,tm));
 }
 if(k==19&&p.y<0.)rgb*=1.64;
 // Local lighting in the limestone chamber, in world metres.
 if(p.y<5.74 && p.z<5.86 && (k==5||k==6||k==8||k==18||k==19||k==46||(k>=89&&k<=94))){
  vec3 beam=vec3(0.);
  float spark=0.,pool=0.,paper=0.;
  vec3 reflected=reflect(-V,N);
  const float positions[5]=float[5](-8.,-6.44,-4.7,-2.86,-1.44);
  for(int id=0;id<5;id++){
   float y=positions[id];
   vec3 centre=vec3((1.89+.16*cos(y))*sign(p.x),y,.837);
   vec3 gap=centre-p;
   float dd=dot(gap,gap);
   vec3 dir=gap*inversesqrt(.000001+dd);
   float pulse=.981+.015*sin(clockTime*2.67+y*18.)+.012*sin(1.939*clockTime+centre.x*33.);
   float attenuation=pulse*.388/(.176+dd)*exp2(-.474*dd);
   float nl=dot(dir,N);
   float direct=clamp(.31+.69*nl,0.,1.);
   if(k>=89&&k<=91)direct+=.46*max(-nl,0.);
   beam+=vec3(1.,.443,.126)*attenuation*direct;
   float fres=.038+.87*pow(1.-sat(dot(N,V)),5.);
   spark+=attenuation*fres*(1.82*pow(sat(dot(dir,reflected)),32.)+6.7*pow(sat(dot(dir,reflected)),164.));
   pool+=attenuation;
   paper+=exp(-32.*dd);
  }
  vec3 h=vec3(1.,.554,.213);
  vec3 cool=vec3(.117,.299,.337);
  vec3 glow=cool*(.23+.62*sat(.6+.5*N.z));
  vec3 key=vec3(.524,.611,.72)*sat(dot(N,normalize(vec3(-.47,-.3,.78))));
  float rimlight=pow(sat(dot(-V,sun)),2.)*smoothstep(.4,4.7,p.y);
  vec3 day=key+vec3(3.4,1.87,.49)*(.28+.72*lam)*rimlight;
  if(k==89||k==90||k==91){
   vec2 b=leaf;
   float sharp=1.-smoothstep(.012,.078+fwidth(b.x)*.49,abs(b.x));
   float phase=b.y*11.-1.56*abs(b.x)+.093*sin(9.*b.y);
   float vein=1.-smoothstep(.012,.111+min(.4,fwidth(phase)*.51),abs(fract(phase)-.5));
   float grit=texture(tex,vec2(l.x+l.z*.52,l.y+l.z)*3.62).g;
   float speck=texture(tex,b*vec2(.17,.54)+l.y*.21).r;
   float rose=float(k==91);
   vec3 silk=c*(.78+.31*grit+.34*(speck-.49)+.167*vein+.252*sharp);
   silk=mix(silk,silk*vec3(1.7,1.119,.72),smoothstep(.58,.94,grit)*.55);
   silk+=vec3(.014,.031,.013)*sharp*(1.-rose);
   float soil=.62+.38*smoothstep(.018,.22,p.z);
   rgb=silk*(glow+beam*1.18+day+vec3(.07,.114,.137)*sat(N.z))*soil;
   rgb+=spark*h*mix(.9,.19,rose)+rose*c*vec3(.108,.058,.019);
   rgb+=vec3(.079,.167,.211)*(.18+.59*grit)*pow(sat(reflected.z),11.);
   rgb+=vec3(.086,.137,.164)*rim*(.24+.76*speck);
   rgb+=vec3(.181,.093,.029)*rimlight*abs(b.x)*(.11+.64*grit);
  }
  if(k==46)rgb=c*(glow+day*.61+beam*.78);
  if(k==92){
   vec3 r=reflect(-V,N);
   rgb=vec3(.041,.162,.188)*(.71+.31*r.z)+vec3(.426,.948,1.08)*pow(sat(r.z),12.);
   rgb+=h*min(5.3,5.7*spark)+vec3(.369,.586,.816)*rim;
  }
  if(k==93||k==94){
   float flute=.5+.5*cos(leaf.x*97.39+.29*sin(9.*leaf.y));
   float freckle=texture(tex,l.xy*3.63).g;
   float sparkle=smoothstep(.6,.81,freckle);
   rgb=c*(glow+beam*.31+vec3(.124,.55,.816)*(.141+.331*flute+.41*sparkle)*(.32+.68*smoothstep(.06,.24,p.z)));
   rgb+=c*.081*sat(N.z)+vec3(.116,.247,.389)*rim+spark*h;
   rgb*=.63+.72*freckle;
  }
  if(k==5)rgb+=al*(.103+beam*.58)+h*spark*.17;
  if(k==8 || k==18){
   float metal=smoothstep(.184,.85,c.r)*smoothstep(.059,.39,c.g);
   rgb*=mix(vec3(.726,.751,.79),vec3(.49,.547,.634),metal);
   rgb+=al*beam*(.47+.43*metal)+h*min(2.46,spark)*(.23+.67*metal);
   rgb+=vec3(.058,.12,.178)*pow(sat(reflected.z),7.)*(.37+.5*metal);
  }
  if(k==19 && p.y<-.985 && p.z>.64 && p.z<1.05){
   float fibre=texture(tex,p.xy*1.58+p.z*1.13).g;
   float ring=.52+.48*cos(p.z*392.+.073*fibre);
   float core=smoothstep(.18,.46,paper);
   float iris=1.-smoothstep(.02,.163,abs(p.z-.837));
   vec3 shell=mix(vec3(.951,.313,.042),vec3(4.77,1.94,.388),.18+.66*core+.16*iris);
   rgb=shell*(.71+.291*fibre+.081*ring)*(.53+.47*iris)*(.75+.25*sat(-N.y));
  }
  if(k==6){
   vec4 slick=texture(tex,p.xy*.996);
   float wet=smoothstep(.377,.623,slick.r+.174*(slick.g-.41));
   vec2 fa=p.xy-footA.xy-vec2(.0,.119);
   vec2 fb=p.xy-footB.xy-vec2(.0,.119);
   float ground=exp(-sq(fa*vec2(8.49,5.86)))*(1.-smoothstep(.093,.204,footA.z));
   ground+=exp(-sq(fb*vec2(8.49,5.86)))*(1.-smoothstep(.093,.204,footB.z));
   rgb+=al*beam*.73+vec3(1.,.527,.193)*spark*(.052+.29*wet);
   rgb*=1.-.86*sat(ground);
   rgb+=vec3(.007,.062,.081)*smoothstep(1.13,1.7,abs(p.x))*exp(-1.7*abs(p.y+3.8))*(.58+slick.g);
  }
 }
 if(k==19&&p.y>6.)rgb*=.61;
 if(k==19&&season==2){
  float shadeID=sin(2.17*p.x+.91*p.y);
  rgb*=mix(vec3(1.24,.29,.21),vec3(1.,.87,.68),smoothstep(-.68,.41,shadeID));
  float rib=pow(.5+.5*cos(p.z*112.),6.);
  float paper=.51+.48*texture(tex,p.xz*1.086+p.y).r;
  rgb*=mix(vec3(.54,.21,.11),vec3(1.22,.97,.79),sat(.32+dot(N,V)))*paper*(1.-.21*rib);
 }
 if(k==44&&p.y>56.){
  vec2 brick=vec2((p.x+.72*p.y)*1.19,p.z*3.61);
  brick.x+=floor(brick.y)*.5;
  vec2 joints=abs(fract(brick)-.5);
  float line=max(joints.x,joints.y);
  float wet=1.-smoothstep(2.91,3.81,p.z+texture(tex,p.xy*.52).r*.45);
  rgb=mix(rgb,vec3(.031,.054,.066)*(.61+texture(tex,floor(brick)*.066).g),.29);
  rgb*=1.-.33*smoothstep(.396,.492,line)-wet*.31;
  rgb+=vec3(.21,.079,.026)*fire+wet*vec3(.012,.044,.048);
 }
 if(k==52){
  vec2 q=p.xy*vec2(.29,.7)+clockTime*vec2(.017,-.063);
  float rip=texture(tex,q).g;
  float ring=abs(length(p.xy-vec2(-16.,111.))-17.);
  float foam=exp(-.94*ring)*smoothstep(.34,.87,rip+.13*sin(17.*ring-clockTime*2.4));
  rgb+=vec3(.092,.209,.208)*foam+vec3(.33,.142,.029)*fire;
  rgb+=vec3(.002,.058,.061)*(.39+rip)*smoothstep(10.,55.,eye.z);
 }
 if(k<=2&&tm<33.49){
  float edge=pow(1.-sat(dot(N,V)),2.);
  float back=sat(dot(N,normalize(vec3(-.62,1.,.39)))+.27);
  float front=sat(dot(N,normalize(vec3(1.,.19,.23))));
  float expose=smoothstep(9.5,12.62,tm);
  rgb*=.81+.19*sat(N.z+.68);
  rgb+=vec3(1.,.496,.057)*(1.58+3.36*expose)*edge*back;
  rgb+=vec3(.201,.354,.454)*front*edge*(1.-expose);
  rgb+=vec3(.89,.226,.03)*pow(front,4.)*exp(-abs(p.y+.67)*1.81);
 }
 if(k==1&&tm>8.43&&tm<10.35){
  vec3 K=normalize(vec3(.28,-.51,.94));
  vec3 soft=vec3(.33,.309,.325)+vec3(.982,.703,.381)*sat(dot(N,K)*.7+.315);
  vec3 shade=c*soft+vec3(.081,.105,.135)*rim+.027*pow(sat(dot(N,normalize(K+V))),12.);
  rgb=mix(rgb,shade,.76);
 }
 if(k==1){
  // Rest-space pores. Material coordinates are taken from the unposed mesh,
  // so they neither swim across the hand nor slip during the final head turn.
  vec3 st=(l-vec3(0.,-8.,1.1));
  float broad=texture(vapor,st*.193).r;
  float grain=texture(vapor,st*3.67).r;
  vec4 fine=texture(tex,vec2(st.x+.63*st.y,st.z-.41*st.y)*5.46);
  float pigment=sat(1.-smoothstep(.084,.49,c.b));
  float tissue=.937+.072*broad+.042*(grain-.47)+.055*(fine.g-.43);
  rgb*=tissue;
  vec3 Ns=normalize(N+.076*vec3(fine.ba-.5,grain-.5));
  float roll=pow(sat(1.-dot(V,Ns)),2.41);
  vec3 key=normalize(vec3(.641,.489,.631));
  float bounce=.57+.43*dot(Ns,key);
  rgb+=vec3(.048,.046,.037)*pow(sat(dot(Ns,normalize(key+V))),16.)*grain;
  if(tm>33.49){
   float back=sat(dot(Ns,normalize(vec3(-.527,-.711,.369))));
   float mask=pow(sat(1.-dot(V,Ns)),1.53);
   vec3 sky=vec3(.108,.181,.248)*roll*(.41+.59*sat(Ns.z+.5));
   rgb*=mix(vec3(.947,.892,.86),vec3(1.031,1.007,.949),bounce);
   rgb+=vec3(1.42,.641,.113)*back*mask*(.58+.42*grain)+sky;
   rgb+=vec3(.17,.109,.053)*sat(Ns.x*.89+Ns.z*.61)*roll;
   float snout=exp(-sq((st.xz-vec2(.022,1.07))*vec2(3.72,9.33)));
   float spots=smoothstep(.602,.844,.93*texture(vapor,st*1.36).r+.16*fine.r);
   rgb*=1.-.149*spots*snout*pigment;
   rgb+=vec3(.199,.032,.004)*snout*pigment*(.31+.36*fine.r);
   rgb+=vec3(.061,.069,.091)*pow(sat(dot(Ns,normalize(key+V))),43.)*(.35+.66*fine.r);
  }else{
   rgb+=vec3(.083,.114,.179)*roll*sat(.68+.53*N.z)*.49;
   rgb*=vec3(.991,.958,.935);
  }
 }
 if(k==2&&tm>33.49){
  // The source model carries a fixed black pupil in front of the iris.
  // Expose only the continuous iris surface for the tracked close-up.
  if(c.r<.015)discard;
  bool r=l.x>.0;
  vec3 axisU=r?vec3(.708,-.706,-.006):vec3(.823,.568,.006);
  vec3 axisV=r?vec3(-.182,-.191,.965):vec3(.145,-.22,.965);
  vec3 offset=l-(r?vec3(.1775,-7.937,2.2295):vec3(-.1222,-7.91,2.2295));
  vec2 uv=vec2(dot(offset,axisU),dot(offset,axisV))/.0648;
  // Aim at the moving butterfly in world space. The eye has two
  // concentric surfaces so use a common rest-space radial coordinate.
  vec3 fixation=normalize(guide-vec3(.015,4.48,2.267));
  vec2 gaze=fixation.xz*vec2(.379,.362)+vec2(r?-.041:.038,.077);
  gaze*=.66+.34*smoothstep(33.82,34.41,tm);
  vec2 fibreUV=uv-gaze*(1.-smoothstep(.47,1.063,length(uv)));
  float rad=length(fibreUV),a=atan(fibreUV.y,fibreUV.x);
  float stop=1.-smoothstep(.5,.91,rad);
  float lacuna=texture(tex,vec2(a*.167,rad*.096)).r;
  float thread=.5+.5*sin(a*83.+6.6*lacuna+1.18*sin(a*16.+rad*12.));
  thread=.69*thread+.31*(.5+.5*cos(a*134.+rad*7.4+9.74*lacuna));
  float duct=texture(tex,vec2(a*.723,rad*.09)).g;
  float fibres=.63*lacuna+.41*duct+.19*thread;
  vec3 emerald=mix(vec3(.019,.081,.036),vec3(.287,.562,.116),sat(fibres));
  emerald=mix(emerald,vec3(.683,.482,.069),stop*.39*thread);
  float boundary=length(uv-vec2(r?.064:-.064,.078));
  emerald*=.135+.865*(1.-smoothstep(.736,1.019,boundary));
  emerald*=.82+.27*sat(.5-uv.y);
  float pupilDistance=length((uv-gaze)*vec2(1.,.956));
  float pupilSize=.499-.024*smoothstep(34.27,35.27,tm)+.022*smoothstep(36.42,37.01,tm);
  float edgeWidth=.009+clamp(fwidth(pupilDistance)*.54,0.,.037);
  float pupil=1.-smoothstep(pupilSize-edgeWidth,pupilSize+edgeWidth,pupilDistance);
  emerald+=vec3(.123,.056,.006)*exp(-45.*abs(pupilDistance-pupilSize-.04));
  emerald=mix(emerald,vec3(.003,.008,.011),pupil);
  vec3 R=reflect(-V,N);
  float reflected=smoothstep(-.24,.87,R.z)*.048;
  float crescent=pow(sat(dot(R,normalize(vec3(.086,.451,.621)))),8.);
  rgb=emerald+vec3(.203,.351,.446)*reflected+vec3(.171,.213,.294)*crescent;
  float reflection=exp(-sq((uv-(gaze*1.71+vec2(.079,.035)))*vec2(8.,12.)));
  rgb+=vec3(.513,.251,.048)*reflection;
  float catchlight=exp(-sq((uv-vec2(.243,.261))*vec2(11.4,13.5)));
  float pin=exp(-sq((uv-vec2(.112,.346))*vec2(24.,22.)));
  rgb+=vec3(1.86,1.71,1.32)*(catchlight+.7*pin)+vec3(.178,.392,.514)*pow(sat(-uv.y),4.)*.19;
 }
 if(p.y<6.&&tm<19.2 ||tm>33.49){
  vec3 vec=guide-p;float d2=dot(vec,vec);
  if(k!=36&&k!=33)rgb+=vec3(1.,.489,.131)*(.045/(d2+.042))*(.19+sat(dot(N,normalize(vec))))*(al+.2);
 }
 // The ambient, reflected and direct terms are kept separate from self-lit
 // paper, windows, spray and other sources. Geometry stays in local space.
 if(lightBake.r+lightBake.g>.002 && k!=9 && k!=19 && k!=21 && k!=43 && k!=65 && k!=76 && k!=85 && k!=93 && k!=94){
  float cavity=smoothstep(.064,.872,lightBake.r);
  float skyBlocked=smoothstep(.16,.994,lightBake.g);
  float buried=smoothstep(.56,.89,lightBake.a)*smoothstep(.446,.899,lightBake.r);
  bool chamber=season==0 && p.y<5.89;
  float local=lightBake.b*lightBake.b;
  float indoor=chamber?1.:0.;
  float direct=chamber?0.:shade*lam;
  float veil=(.497*cavity+.213*skyBlocked+.154*buried)*(1.-.59*direct);
  if(chamber)veil*=.73;
  if(k==86||k==89||k==90||k==91)veil*=.83;
  if(k==79)veil*=.523;
  if(k==69&&season==3)veil*=.64;
  vec3 filteredSky=vec3(.858,.963,1.077)*(1.-veil);
  float occlusionTint=.27+.41*skyBlocked;
  rgb*=mix(vec3(1.-veil),filteredSky,occlusionTint);
  // Warm light recovered by the cones grazing a window or lantern shell.
  vec3 surface=clamp(rgb,vec3(.009),vec3(.421));
  if(k==18||k==8||k==44||k==11||k==90)surface=mix(surface,max(al,.018),.47);
  float summer=(season==2 || season==3)?1.61:1.;
  rgb+=vec3(1.,.398,.105)*(.376+2.98*surface)*local*summer*(1.-.25*buried);
  rgb+=vec3(.016,.031,.051)*sat(.49+.51*N.z)*(1.-lightBake.g)*(.63+.37*shade);
  if(k==89||k==90||k==91){
   vec3 point=vec3(sign(p.x)*1.89,p.y,.834)-p;
   float shade=exp(-4.32*dot(point,point)-2.6*abs(sin((p.y+1.441)*1.912)));
   rgb+=c*vec3(1.,.539,.161)*shade*sat(.36+.76*abs(N.x))*2.75;
  }
 }
 if(k==1 && tm<33.49){
  vec3 softNormal=normalize(N+vec3(0.,.08,.13));
  vec3 spill=vec3(.064,.123,.184)*sat(dot(softNormal,normalize(vec3(.68,-.72,.214))));
  float warm=sat(.52+.48*dot(softNormal,normalize(vec3(-.526,-.677,.574))));
  vec3 diffusivity=c*vec3(.084,.063,.027)*(.58+.42*warm);
  rgb+=spill*.256+diffusivity*mix(.43,1.,smoothstep(.1,.55,p.z));
  rgb*=1.-.53*(1.-smoothstep(.006,.12,p.z));
 }
 if(p.y>6.){
  float glow=pow(sat(dot(-V,sun)),12.);
  if(k==44||k==47||k==10){
   vec3 d=p*vec3(.136,.148,.19);
   float rough=texture(vapor,d).r+.53*texture(vapor,d*3.18).r;
   rgb*=.46+.77*rough;
   rgb+=vec3(.07,.114,.107)*sat(.12+.88*N.z)*smoothstep(.71,1.26,rough);
   if(k==47)rgb+=vec3(.167,.106,.021)*smoothstep(.51,1.21,rough)*sat(.24+.76*dot(N,sun));
  }
  float mist=texture(tex,p.xy*.022+tm*.0016).r;
  float fog=1.-exp(-max(dist-9.,0.)*(.00486+glow*.0012)-max(0.,-p.z-1.+mist*5.)*.113);
  vec3 haze=mix(vec3(.068,.217,.331),vec3(.934,.431,.17),glow);
  haze+=vec3(1.,.54,.18)*pow(sat(dot(-V,sun)),126.)*.38;
  float shaft=texture(tex,vec2((p.x+.207*p.y)/max(4.,p.y)*1.28+.08*mist+.001*tm,.37)).r;
  haze+=vec3(.7,.39,.08)*glow*smoothstep(.43,.85,shaft);
  float fogbank=smoothstep(.18,.94,mist)*exp(-.132*abs(p.z+3.4-mist*3.));
  fog=1.-(1.-fog)*(1.-.237*fogbank);
  if(k==10)rgb*=.61;
  if(k==12)rgb+=vec3(.09,.126,.14)*smoothstep(.09,.55,c.g);
  if(p.y>56.&&eye.y>35.){
   float city=smoothstep(35.,59.,eye.y);
   rgb+=city*(vec3(.317,.106,.046)*sat(.9-N.z)+.126*vec3(.097,.23,.39))*al*(k==18?1.:0.);
   fog*=1.-city*.55;
  }
  if(season>0){
   vec3 amber=vec3(1.14,.57,.27);
   float distanceFog=1.-exp(-max(0.,dist-15.)*.0094);
   if(k==54){
    vec3 geological=rgb;
    vec3 r=p*vec3(.035,.033,.043);
    float ripple=texture(vapor,r*.46).r;
    vec2 st=vec2(p.x+.72*p.y-.12*p.z,p.z*.49+.132*p.x+.15*p.y);
    vec4 flute=texture(tex,st*vec2(.29,.042)+.096*ripple);
    vec4 stone=texture(tex,st*vec2(.64,.33)+.083*flute.gr);
    vec4 grain=texture(tex,st*vec2(1.63,2.06));
    float fault=smoothstep(.17,.77,stone.g*.69+flute.r*.48+grain.g*.24-.164);
    float crack=1.-smoothstep(.002,.039+fwidth(flute.r),abs(flute.r+.058*stone.g-.54));
    float mass=texture(vapor,r).r+.43*texture(vapor,r*3.43).r;
    float ledge=smoothstep(.456,.79,.36*N.z+.27*stone.g+.455*mass+.17*flute.g);
    vec3 rock=mix(vec3(.014,.028,.043),vec3(.126,.146,.172),sat(.67*mass+.69*fault-.36));
    rock*=.48+.68*fault+.366*grain.g-.31*crack;
    vec3 canopy=mix(vec3(.007,.048,.044),vec3(.081,.147,.061),smoothstep(.22,.97,.57*stone.r+.58*flute.g+.21*grain.g));
    rock=mix(rock,canopy*(.46+.88*grain.r),ledge);
    vec3 nm=normalize(N+vec3(.46*(flute.b-.5)+.25*(stone.b-.5),.39*(stone.a-.5),.43*(grain.r-.5)));
    float daylight=sat(dot(nm,sun)+.04)*shade;
    float orient=sat(dot(nm,normalize(vec3(-.53,-.21,.86))));
    rgb=rock*(vec3(.29,.443,.631)+vec3(.653,.793,.93)*orient+vec3(2.71,1.49,.68)*daylight);
    rgb+=vec3(.136,.084,.058)*daylight*pow(sat(.46+.51*grain.g+.12*stone.r),3.);
    rgb=mix(rgb,geological,.789);
   }
   float twilight=season==2?.67:(season==3?.88:0.);
   float shaftSun=pow(sat(dot(-V,sun)),8.);
   vec3 air=mix(vec3(.106,.246,.354),amber,shaftSun);
   air=mix(air,vec3(.026,.079,.172)+vec3(.107,.157,.226)*shaftSun,twilight);
   if(k!=61&&k!=76&&k!=65&&k!=43&&k!=19&&k!=64&&k!=63&&k!=67&&k!=69&&k!=79&&k!=71&&k!=72)rgb*=mix(vec3(1.),vec3(.27,.47,.79),twilight);
   if(k==19||k==43||k==61||k==76)distanceFog*=.66;
   if(k>=30&&k<=33)distanceFog*=.19;
   rgb=mix(rgb,air,distanceFog);
   fog*=.33*(1.-twilight);
   if(k==52)fog*=.25;
  }
  if(vista>.0){
   vec3 preCity=rgb;
   if(k==54||k==10){
    float strata=texture(vapor,p*.018).r+.42*texture(vapor,p*.077).r;
    rgb=mix(vec3(.014,.036,.059),vec3(.085,.137,.144),strata*.79)+rgb*.22;
    rgb*=.49+.45*sat(N.z)+.53*strata;
    if(k==54)rgb*=.11+.52*smoothstep(.23,1.31,strata);
   }
   float rangeFog=1.-exp(-.0108*max(0.,dist-46.));
   float backlit=pow(sat(dot(-V,sun)),6.);
   float high=1.-smoothstep(6.,31.,p.z);
   float distant=smoothstep(123.,171.,p.y);
   float valley=smoothstep(35.,87.,dist)*high;
   float depthMist=min(.94,rangeFog+.166*valley+.145*distant);
   if(k==52)depthMist*=.67;
   vec3 farHaze=mix(vec3(.194,.339,.47),vec3(1.17,.618,.294),backlit);
   rgb=mix(rgb,farHaze*(.74+.36*high+.21*distant),depthMist);
   rgb=mix(preCity,rgb,vista);fog*=mix(1.,.48,vista);
  }
  if(k==19||k==76)fog*=.39;if(k==52)fog*=.32;if(k==49)fog*=.24;
  if(k==12||k==40||k==41||k==95){
   float m=smoothstep(.036,.32,c.g);
   fog*=.34+.66*m;
   if(k==41||k==95)fog*=.484;
  }
  if(k>=30&&k<=33)fog*=.036;
  if(k==12||k==40)rgb*=season==4?vec3(.626,.749,.872):vec3(.934,.971,1.012);
  rgb=mix(rgb,haze,fog);
  if(k<30||k>33)rgb+=vec3(.24,.19,.14)*glow*pow(sat(shaft+.04),3.)*smoothstep(10.,24.,dist);
 }else if(eye.y<0.)rgb=mix(rgb,vec3(.042,.118,.218),.106*(1.-exp(-.12*dist)));
 frag=vec4(max(rgb,vec3(.0)),k<=3?0.:(k>=30&&k<=33?.325:1.));
 if(k==95)frag.a=(season==0?1.-smoothstep(32.,41.,eye.y):1.)*(.19+.44*c.g)*(.4+.6*smoothstep(.0003,.0031,c.b))*(1.-smoothstep(.12,1.22,dot(leaf,leaf)));
}
