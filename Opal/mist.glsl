#version 430
uniform sampler2D zbuf;
uniform sampler3D vapor;
uniform mat4 inv;
uniform vec3 eye;
uniform float tm;
in vec2 uv;out vec4 fogColor;
float sat(float f){return clamp(f,0.,1.);}
float noise(vec3 p){return textureLod(vapor,p,0.).r;}
void main(){
 float z=texture(zbuf,uv).r;
 vec4 a=inv*vec4(uv*2.-1.,z*2.-1.,1.);
 vec3 ray=a.xyz/a.w-eye;
 float dist=min(56.,length(ray));
 ray=normalize(ray);
 vec3 sun=normalize(vec3(-.207,1.,.168));
 float h=pow(sat(dot(ray,sun)),27.);
 float shaft=0.;
 vec4 accum=vec4(0.);
 float seed=fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));
 float start=min(dist,max(0.,(5.65-eye.y)/max(.1,ray.y)));
 float stepSize=(dist-start)/30.;
 for(int i=0;i<30;i++){
  float t=start+stepSize*(float(i)+seed);
  vec3 p=eye+t*ray;
  vec3 q=(p+vec3(-.27*tm,0.,-.037*tm))*vec3(.016,.013,.025);
  float a=noise(q)+.38*noise(q*2.57)+.18*noise(q*6.76);
  float dens=sat(.36-.091*p.z+a-.96)+.17*sat(a-.84)*exp(-.09*abs(p.z-4.));
  float light=sat((noise((p-sun*p.y+vec3(.16*tm,0,0))*.013)-.34)*2.6);
  shaft+=light*stepSize*.015*(1.-accum.a);
  vec3 col=mix(vec3(.187,.42,.622),vec3(1.34,.786,.41),light*.53+h*.44);
  float k=1.-exp(-dens*stepSize*.284);
  accum+=vec4(col,1.)*k*(1.-accum.a);
 }
 fogColor=accum+vec4(vec3(1.,.55,.22)*shaft*(.039+h*.55),0.);
}
