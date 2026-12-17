#version 430
in vec3 pos,nrm,col;
in float id;
uniform float tm,clockTime;
uniform mat4 M,T;
out vec3 p,n,c,l;
flat out int k;out vec2 leaf;
void main(){
 p=(T*vec4(pos,1.)).xyz;l=pos;n=mat3(T)*nrm;c=col;k=int(id+.5);
 if(k==49){
  float t=tm-19.;
  float speed=1.06+c.b*.21;
  p+=vec3(-speed*t,.18*t,.41*sin(.61*t+c.b*3.)+.086*sin(1.11*t+c.g)+.084*t);
  p.z+=c.r*(.218*sin(clockTime*(5.8+.17*c.g)+c.g-1.24*c.r)+.053);
 }
 if(k==50){
  p+=vec3(.33*sin(.671*tm+c.r),.206*cos(c.r+.465*tm),.266*sin(.77*tm+c.r*3.));
 }
 if(k==41){
  float u=fract(c.r+clockTime*.33);
  p+=vec3(c.g*.76*u+.12*u*u,-1.48*u-.47*c.b*u,-17.3*u*u);
 }
 if(k==12||k==40){
  float ph=26.*c.y-8.34*clockTime+3.*c.z;
  p.xy+=c.y*vec2(.064*sin(ph)+.038*sin(ph*2.42),.066*cos(ph*.875));
 }
 int j=gl_VertexID%4;leaf=vec2(j==0?-1.:(j==2?1.:0.),j==1?-1.:(j==3?1.:0.));
 gl_Position=M*vec4(p,1.);
}
