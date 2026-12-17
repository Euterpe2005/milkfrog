#version 430
in vec3 pos,nrm,col;
in float id;
uniform mat4 M,T;
out vec3 p,n,c,l;
flat out int k;
void main(){
 p=(T*vec4(pos,1.)).xyz;l=pos;n=mat3(T)*nrm;c=col;k=int(id+.5);
 gl_Position=M*vec4(p,1.);
}
