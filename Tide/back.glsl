#version 430
in vec2 uv;out vec4 frag;
uniform mat4 inv;uniform vec3 eye;uniform sampler2D clouds;
void main(){
 vec4 d=inv*vec4(uv*2.-1.,1.,1.);
 vec3 v=normalize(d.xyz/d.w-eye);
 vec2 st=v.xz/max(v.y,.01)/vec2(3.68,2.88)+.5;
 st=.5+vec2(atan(v.x,v.y)/2.81,asin(clamp(v.z,-1.,1.))/2.92);
 vec3 sky=texture(clouds,st).rgb;
 sky=mix(vec3(.58,.61,.69),sky,smoothstep(-.18,.075,v.z));
 frag=vec4(sky,1.);
}
