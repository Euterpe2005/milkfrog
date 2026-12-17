#version 430
in vec3 pos,nrm,col;
in float id;
uniform float tm;
uniform mat4 M,T;
out vec3 p,n,c,l;
flat out int k;out vec2 leaf;
void main(){
 p=(T*vec4(pos,1.)).xyz;l=pos;n=mat3(T)*nrm;c=col;k=int(id+.5);
 if(k==41){
  float u=fract(c.r+tm*.33);
  p+=vec3(c.g*.76*u+.12*u*u,-1.48*u-.47*c.b*u,-17.3*u*u);
 }
 if(k==12||k==40){
  float ph=26.*c.y-8.34*tm+3.*c.z;
  p.xy+=c.y*vec2(.064*sin(ph)+.038*sin(ph*2.42),.066*cos(ph*.875));
 }
 int j=gl_VertexID%4;leaf=vec2(j==0?-1.:(j==2?1.:0.),j==1?-1.:(j==3?1.:0.));
 gl_Position=M*vec4(p,1.);
}
