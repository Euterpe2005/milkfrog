#version 430
in vec2 uv;
out vec4 color;
uniform sampler3D vapor;
vec3 sun=normalize(vec3(-.207,1.,.168));
float f(vec3 p){
 float a=textureLod(vapor,p*.01,0).r;
 a+=.48*textureLod(vapor,p*.024,0).r;
 a+=.21*textureLod(vapor,p*.055,0).r;
 a+=.10*textureLod(vapor,p*.126,0).r;
 a+=.048*textureLod(vapor,p*.3,0).r;
 return a;
}
float density(vec3 p){
 return max(0.,f(p*vec3(1.4,1.4,1.67))-.987-.036*abs(p.z-5.)-.012*(p.z-5.)*(p.z-5.));
}
void main(){
 float phi=(uv.x-.5)*6.283185307,theta=(uv.y-.5)*3.141592654;
 vec3 ray=vec3(sin(phi)*cos(theta),cos(phi)*cos(theta),sin(theta));
 float d=length(ray-sun),h=max(0.,ray.z);
 vec3 sky=mix(vec3(1.28,.541,.217),vec3(.006,.098,.249),smoothstep(-.02,.43,h));
 sky+=vec3(1.,.46,.09)*(.107/(d+.04)+1.88*exp(-d*10.));
 vec4 vol=vec4(0);
 if(h>.012)for(int i=0;i<200;i++){
  float t=(1.8+float(i)*.0336)/h;
  vec3 p=ray*t+vec3(37,15,0);
  float a=density(p);
  if(a>0.){
   float sh=density(p+sun*.46)+density(p+sun*1.28)*.76+density(p+sun*3.)*.62;
   vec3 c=mix(vec3(.063,.089,.168),vec3(.586,.295,.204),clamp(.39+p.z*.044-a,0.,1.));
   c+=vec3(2.36,.99,.369)*exp(-sh*7.)*(.7+1.8*exp(-d*6.));
   c=mix(c,sky,smoothstep(25.,105.,t)*.66);
   float op=1.-exp(-a*.1512/h);
   vol+=vec4(c,1.)*op*(1.-vol.a);
  }
  if(vol.a>.992)break;
 }
 // The optical path to the deck becomes very long at the horizon.
 // Extinction attenuates cloud contrast continuously into the haze.
 vol*=smoothstep(.012,.102,h);
 vec3 rgb=sky*(1.-vol.a)+vol.rgb;
 rgb+=vec3(1.,.66,.28)*(.024/(d+.008)+exp(-d*d*130.)*.95);
 rgb+=vec3(19.,12.,5.3)*(1.-smoothstep(.0287,.0299,d))*(1.-vol.a*.8);
 color=vec4(rgb,1.);
}
