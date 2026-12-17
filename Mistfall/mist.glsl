#version 430
uniform sampler2D zbuf;
uniform sampler3D vapor;
uniform sampler2DShadow shadow;
uniform mat4 inv,L;
uniform vec3 eye,matriarch,calf,outrider;
uniform float tm;uniform int season;
in vec2 uv;out vec4 fogColor;
float sat(float f){return clamp(f,0.,1.);}
float noise(vec3 p){return textureLod(vapor,p,0.).r;}
float plume(vec3 p,vec3 loc,float w){
 float t=loc.z-p.z;
 vec2 d=(p.xy-loc.xy-vec2(t*.037,-sqrt(max(t,0.))*.65))/max(vec2(.09),vec2(w+.16*t,.37+.125*t));
 float e=exp(-dot(d,d))*smoothstep(-.31,3.14,t);
 vec2 halo=(p.xy-loc.xy-vec2(.04*t,-.32-.46*sqrt(max(0.,t))))/vec2(w+1.08,1.47+.073*max(0.,t));
 return e+.49*exp(-dot(halo,halo))*smoothstep(-.81,.94,t);
}
uniform sampler3D billowTex;
// Smallest cells erode the turbulent edge of the deck. These coordinates
// are entirely in world space. The cloud layer never follows the lens.
float densityAt(vec3 p,float detail){
 vec3 q=p+vec3(-.185,.11,-.022)*(tm-105.);
 vec3 r=q*vec3(.0046,.0049,.0076)+vec3(.186,.576,.743);
 float shelf=noise(r)-.50;
 float whorl=noise(r*2.35+vec3(.02,.06,.22))-.50;
 vec4 cells=textureLod(billowTex,q*vec3(.022,.021,.029)+.046*whorl+vec3(.07,.0,.378),0.);
 float local=dot(cells-.45,vec4(.52,.29,.14,.05));
 float relief=15.3*shelf+4.12*whorl+9.78*local;
 // Secondary turrets sit on larger mounds, with loose wisps at the crest.
 float turret=dot(cells-.43,vec4(.54,.442,.264,.092));
 float ledge=12.08+6.81*tanh(.172*relief)+1.86*max(-.31,turret);
 // The leading camera starts inside a shallow channel in the cloud field.
 ledge-=3.74*(1.-smoothstep(15.,38.,p.y));
 vec3 wake=p-matriarch;
 float swell=exp(-dot(wake.xy*vec2(.116,.248),wake.xy*vec2(.116,.248))-.047*wake.z*wake.z);
 float spiral=cos(wake.y*1.46+.58*wake.x+whorl*4.16);
 float base=ledge-p.z+swell*(1.49*spiral-.91);
 // Paired vortices roll along the slipstream as the animal clears the deck.
 float aft=max(0.,-wake.x-1.5);
 float curlZ=wake.z+1.08+.165*aft;
 float curlY=abs(wake.y+.158*wake.x)-2.32-.12*aft;
 float rolled=exp(-.204*curlY*curlY-.151*curlZ*curlZ-.005*aft*aft)*smoothstep(-1.,2.1,aft);
 base+=rolled*(1.06*sin(1.61*curlY+.71*curlZ+.46*wake.x+.91*tm+whorl*5.)+.94);
 vec3 kin=p-calf;
 base+=.71*exp(-.072*kin.x*kin.x-.37*kin.y*kin.y-.106*kin.z*kin.z)*sin(kin.x+1.19*kin.y+.641*tm);
 if(detail>.0&&abs(base)<3.8){
  vec4 f=textureLod(billowTex,q*vec3(.106,.14,.147)+vec3(local*.19-.003*tm),0.);
  vec3 gust=q*vec3(.283,.313,.311)+.157*whorl-.006*tm;
  vec4 edge=textureLod(billowTex,gust+.111*f.xyz,0.);
  float floc=dot(edge-.442,vec4(.57,.241,.166,.109));
  float rim=dot(f-.434,vec4(.54,.277,.183,.113));
  base+=2.71*rim+1.33*floc+1.84*(noise(r*15.81)-.5)+.677*(noise(r*38.51)-.5);
 }
 float under=smoothstep(.22,2.31,7.78-p.z+4.72*whorl);
 return max(under*.79,smoothstep(-.53,1.81,base)*(.857+.143*smoothstep(-.18,.31,turret)));
}
vec4 cumulus(vec3 ray,float limit,float jitter,vec3 sun){
 vec4 sum=vec4(0.);
 vec3 lightDir=normalize(vec3(-.27,.86,.42));
 if(eye.z>23.5&&ray.z>=-.001)return sum;
 float start=0.;
 if(eye.z>23.5)start=max(0.,(eye.z-23.5)/-ray.z);
 float stop=limit;
 if(ray.z<-.0001)stop=min(limit,(eye.z-1.)/-ray.z);
 else if(ray.z>.0001)stop=min(limit,(23.5-eye.z)/ray.z);
 if(stop<=start)return sum;
 float span=stop-start;
 float stride=clamp(span/167.,.064,.79);
 float forward=pow(sat(dot(ray,sun)),11.);
 float t=start+stride*(.22+.56*jitter);
 for(int i=0;i<181;i++){
  if(t>=stop||sum.a>.998)break;
  vec3 pos=eye+ray*t;
  float rho=densityAt(pos,1.);
  if(rho>.0001){
   float ds=.73;
   float optical=0.;
   float reach=.16;
   for(int b=0;b<6;b++){
    vec3 toward=pos+lightDir*reach;
    optical+=ds*densityAt(toward,0.);
    reach+=ds;ds*=1.79;
   }
   float top=1.-densityAt(pos+vec3(.0,.0,1.26),0.);
   vec3 gap=matriarch-pos;
   vec2 shadowXY=(gap.xy-min(12.,max(0.,gap.z))*vec2(-.41,1.31))/vec2(6.31,2.84);
   float eclipse=exp(-dot(shadowXY,shadowXY))*smoothstep(.1,3.,gap.z);
   vec3 young=calf-pos;
   vec2 baby=(young.xy-min(15.,max(0.,young.z))*vec2(-.41,1.31))/vec2(3.116,1.347);
   vec3 farWhale=outrider-pos;
   vec2 other=(farWhale.xy-min(29.,max(0.,farWhale.z))*vec2(-.41,1.31))/vec2(5.17,2.13);
   eclipse=sat(eclipse+exp(-dot(baby,baby))*.78*smoothstep(.08,2.,young.z)+exp(-dot(other,other))*.63*smoothstep(.18,3.,farWhale.z));
   vec3 s=(L*vec4(pos,1.)).xyz*.5+.5;
   float lit=textureLod(shadow,s-vec3(0.,0.,.00032),0.);
   float beam=(1.-.79*eclipse)*(.25+.75*lit);
   float direct=exp(-.91*optical);
   float multiple=exp(-.214*optical);
   float glowEdge=exp(-3.96*optical)*smoothstep(.043,.47,rho);
   vec3 amb=mix(vec3(.034,.062,.114),vec3(.142,.228,.372),.051+.949*top);
   vec3 pale=vec3(.375,.319,.287)*multiple*(.28+.72*beam);
   vec3 bright=vec3(1.85,.943,.409)*direct*beam*(.69+forward*1.83);
   float powder=1.-exp(-rho*3.);
   vec3 c=amb*(1.-.33*eclipse)+pale+bright*(.41+.691*powder);
   c+=vec3(.646,.557,.471)*glowEdge*beam*(.78+forward*.97);
   c=mix(c,vec3(.49,.557,.681)+forward*vec3(.81,.347,.127),1.-exp(-.006*t));
   float absorb=1.-exp(-1.64*rho*stride);
   sum+=vec4(c,1.)*absorb*(1.-sum.a);
  }
  t+=stride;
 }
 return sum;
}
// Breath is released at the moving blowhole, expands, decelerates, then
// drifts astern. The depth limit keeps vapour behind the head when appropriate.
uniform vec3 breathPos,breathUp;
vec4 spout(vec3 ray,float limit,float seed){
 float age=tm-108.41;
 if(age<0.||age>4.19)return vec4(0.);
 vec3 cen=breathPos+breathUp*1.97+vec3(-.94,.21,.0);
 float center=dot(cen-eye,ray);
 vec3 nearest=eye+ray*center-cen;
 float rad=17.91-dot(nearest,nearest);
 if(rad<=0.||center<0.)return vec4(0.);
 float start=max(0.,center-sqrt(rad));
 float stop=min(limit,center+sqrt(rad));
 if(stop<=start)return vec4(0.);
 vec4 sum=vec4(0.);
 float dt=(stop-start)/57.;
 for(int j=0;j<57;j++){
  vec3 p=eye+ray*(start+(float(j)+seed)*dt);
  vec3 v=p-breathPos;
  float h=dot(v,breathUp);
  if(h<-.05||h>5.41)continue;
  float delay=.137*h+.049*h*h;
  float birth=age-delay;
  float power=smoothstep(0.,.29,birth)*(1.-smoothstep(.71,1.64,birth));
  if(power<.005)continue;
  vec3 q=v-breathUp*h;
  q.xy+=vec2(1.48,-.27)*delay;
  vec3 adv=vec3(q.xy,birth*2.32);
  vec4 fil=textureLod(billowTex,adv*.47+.162,0.);
  vec3 energy=fil.rgb-.5;
  q.xy+=energy.xy*(.054+.18*h);
  float radius=.046+.147*h+.036*h*h;
  float jet=exp(-dot(q,q)/(radius*radius));
  float breakup=.42+.63*fil.y+.28*fil.z+.56*energy.x;
  float strength=1.72*power*jet*smoothstep(.02,.47,h)*(1.-smoothstep(2.24,4.82,h+energy.x));
  float density=1.-exp(-max(.0,breakup*strength)*dt/(.19+h*.34));
  vec3 color=mix(vec3(.419,.66,.851),vec3(1.72,1.32,.767),.48+.36*energy.x+.28*jet);
  sum+=vec4(color,1.)*density*(1.-sum.a);
 }
 return sum;
}
void main(){

 float z=texture(zbuf,uv).r;
 vec4 a=inv*vec4(uv*2.-1.,z*2.-1.,1.);
 vec3 ray=a.xyz/a.w-eye;
 float dist=min(128.,length(ray));
 ray=normalize(ray);
 vec3 sun=normalize(vec3(-.207,1.,.168));
 float h=pow(sat(dot(ray,sun)),21.);
 vec4 accum=vec4(0.);
 uvec2 pixel=uvec2(gl_FragCoord.xy);
 uint seed0=pixel.x*1597334677u+pixel.y*3812015801u;
 seed0=(seed0^(seed0>>16))*2246822519u;
 float seed=float(seed0^(seed0>>13))*(1./4294967296.);
 if(season==5){
  vec4 deck=cumulus(ray,dist,seed,sun);
  vec4 jet=spout(ray,dist,seed);
  fogColor=deck*(1.-jet.a)+jet;return;
 }
 float start=min(dist,max(0.,(5.65-eye.y)/max(.1,ray.y)));
 if(eye.z>34.)start=min(dist,max(start,(eye.z-34.)/max(.12,-ray.z)));
 int steps=64;
 float stepSize=(dist-start)/float(steps);
 if(season>=4 && ray.z>.102){
  float upper=max(12.,(25.-eye.z)/ray.z)/float(steps);
  stepSize=mix(stepSize,min(stepSize,upper),smoothstep(.102,.243,ray.z));
 }
 for(int i=0;i<steps;i++){
  float t=start+stepSize*(float(i)+seed);
  vec3 p=eye+t*ray;
  vec3 q=(p+vec3(-.21*tm,0.,-.043*tm))*vec3(.013,.012,.024);
  float a=noise(q)+.44*noise(q*2.57)+.23*noise(q*6.76)+.12*noise(q*16.52);
  vec3 drift=vec3(-.29*tm,.05*tm,.11*tm);
  float billow=noise((p+drift)*.044)+.44*noise((p+drift)*.113);
  vec3 m=p+vec3(.47,.59,.33)*(billow-.72);
  float spray=season>0?0.:plume(m,vec3(5.73,25.47,3.17),1.51)+plume(m,vec3(-7.46,16.19,2.1),.81)+plume(m,vec3(-16.5,30.3,8.93),1.05)
    +plume(m,vec3(10.07,11.96,1.0),.98)+plume(m,vec3(20.19,35.2,12.25),1.51)+plume(m,vec3(-24.81,36.8,15.18),1.43);
  float shelf=exp(-.41*abs(p.z+2.7-2.2*billow))*smoothstep(.63,1.04,billow);
  float canal=smoothstep(50.,67.,p.y)*exp(-.28*abs(p.z-4.5-1.96*(a-.92)))*smoothstep(.79,1.21,a);
  float rising=smoothstep(44.,61.,eye.z)*exp(-.089*abs(p.z-17.-8.*(a-.87)))*smoothstep(.84,1.23,a);
  rising*=smoothstep(11.,41.,length(p.xy-vec2(-16,111)));
  float water=noise(p*.027+vec3(0.,0.,tm*.113));
  float veil=0.;
  if(spray>.0001){
   // Rolling mist blown away from the water, not a stationary bright halo.
   vec3 dynamicP=vec3(p.x-.174*tm,p.y+.24*tm,p.z+.594*tm);
   float swirl=noise(dynamicP*.116);
   vec4 erosion=textureLod(billowTex,dynamicP*.331+.24*swirl,0.);
   float clusters=dot(erosion-.446,vec4(.399,.326,.19,.085));
   veil=smoothstep(.035,.78,.337+clusters*1.64+.67*(swirl-.5)+.46*(water-.52));
   spray*=.357+.674*veil;
  }
  float dens=sat(.27-.091*p.z+a-1.16)+.116*sat(a-.96)*exp(-.12*abs(p.z-3.));
  dens+=spray*(.31+water*.91)*(.27+1.2*billow)+.41*shelf+.094*canal+.114*rising;
  vec3 s=(L*vec4(p,1.)).xyz*.5+.5;
  float light=textureLod(shadow,s-vec3(0.,0.,.00017),0.);
  float sh=clamp(.115+.854*light+.25*(a-.91),.0,1.);
  vec3 col=mix(vec3(.069,.208,.343),vec3(1.73,.811,.316),sh*(.27+h*.58));
  col+=spray*(.3+.29*water)*vec3(.44,.73,1.);
  col+=vec3(.73,.65,.51)*(.21+.77*light)*(shelf*.37+canal*.46+rising*.88);
  col+=vec3(1.,.66,.28)*spray*light*(.26+.78*h);
  float cliffSpray=.0;
  if(season>0){
   float pool=exp(-.58*abs(p.z-3.16-.91*(a-.91)));
   dens=.074*pool*smoothstep(.61,1.17,a)+.028*exp(-abs(p.z-6.)*.16)*smoothstep(.86,1.36,a);
   if(season>=4){
    float height=season==4?5.6:12.8;
    if(season==4){
     float m1=plume(m,vec3(-12.84,32.,13.71),1.44)+plume(m,vec3(12.92,37.1,16.22),1.92);
     float m2=plume(m,vec3(-17.14,52.8,21.24),2.01)+plume(m,vec3(14.99,58.6,22.79),1.77);
     float m3=plume(m,vec3(-8.55,66.38,24.38),2.69)+plume(m,vec3(8.47,66.6,24.22),2.57);
     float dense=m1+m2+m3;
     float gust=noise((p+vec3(-.11,.23,.61)*tm)*.127);
     float surge=noise((p+vec3(-.136,.26,.37)*tm)*.261+.11*gust);
     dense*=.21+.79*smoothstep(.24,.84,.636*gust+.44*surge);
     cliffSpray=dense;
     dens+=dense*(.283+water*.421)*(.12+.93*billow);
    }
    float layer=height-p.z+7.5*(a-.9)+2.4*(billow-.73);
    dens+=smoothstep(-2.2,3.6,layer)*.97;
    col=mix(vec3(.148,.259,.39),vec3(1.234,.788,.443),sat(.19+.42*light-.055*layer+.21*h));
    col+=vec3(.29,.276,.259)*smoothstep(.12,.91,billow)*exp(-abs(layer)*.31);
   }
   if(season==2||season==3)col=vec3(.064,.139,.254)+vec3(.098,.047,.034)*light;
  }
  // A cool veil of fine spray persists in front of the heavy sheet.
  // Its turbulent pockets rise more slowly than the detached droplets.
  float atom=season==0?spray:(season==4?cliffSpray:0.);
  if(atom>.001){
   vec3 curlP=p*vec3(.177,.196,.123)+vec3(-.059,.035,.187)*tm;
   float gust=noise(curlP);
   vec4 cell=textureLod(billowTex,curlP*1.491+.145*gust,0.);
   float wisps=dot(cell,vec4(.48,.29,.16,.07));
   float crests=smoothstep(.356,.77,.612*wisps+.384*gust+.18*water);
   float surge=min(1.,atom)*(.14+.87*crests);
   vec3 scatter=mix(vec3(.436,.683,.847),vec3(1.27,1.17,.936),sat(.29*light+.51*h+.13*gust));
   dens+=.45*surge;
   col=mix(col,scatter,min(.91,2.03*surge));
  }
  float k=1.-exp(-dens*stepSize*.447);
  vec3 shaft=vec3(1.,.535,.18)*(.007+h*.51)*light*stepSize*.017*(.22+.82*a);
  if(season==2||season==3)shaft*=.095;
  accum+=vec4(col*k+shaft,k)*(1.-accum.a);
  if(accum.a>.992)break;
 }
 fogColor=accum;
}
