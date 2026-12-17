#version 430
in vec3 pos,nrm,col;
in float id;
uniform mat4 M,T;
out vec3 p,n,c,l;
flat out int k;out vec2 leaf;
void main(){
 p=(T*vec4(pos,1.)).xyz;l=pos;n=mat3(T)*nrm;c=col;k=int(id+.5);
 int j=gl_VertexID%4;leaf=vec2(j==0?-1.:(j==2?1.:0.),j==1?-1.:(j==3?1.:0.));
 gl_Position=M*vec4(p,1.);
}
