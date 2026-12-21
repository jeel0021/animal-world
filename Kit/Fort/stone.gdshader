shader_type spatial;
uniform sampler2D stone : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D detail : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D orm : repeat_enable, filter_linear_mipmap_anisotropic;
uniform float scale_m = 0.32;
varying vec3 pos;
void vertex(){pos = (MODEL_MATRIX * vec4(VERTEX,1.)).xyz;}
void fragment(){
 vec3 n=normalize(mat3(INV_VIEW_MATRIX)*NORMAL);
 vec3 w=pow(abs(n),vec3(6.));
 w/=dot(w,vec3(1.));
 vec3 q=pos*scale_m;
 vec2 a=vec2(q.z,-q.y), b=q.xz, c=vec2(q.x,-q.y);
 vec3 col=texture(stone,a).rgb*w.x+texture(stone,b).rgb*w.y+texture(stone,c).rgb*w.z;
 vec3 m=texture(orm,a).rgb*w.x+texture(orm,b).rgb*w.y+texture(orm,c).rgb*w.z;
 vec2 x=texture(detail,a).rg*2.-1.,y=texture(detail,b).rg*2.-1.,z=texture(detail,c).rg*2.-1.;
 vec3 grad=vec3(0.,x.y,x.x)*w.x+vec3(y.x,0.,-y.y)*w.y+vec3(z.x,z.y,0.)*w.z;
 NORMAL=normalize(NORMAL+mat3(VIEW_MATRIX)*(grad-n*dot(n,grad))*.83);
 float damp=1.-smoothstep(.15,2.1,pos.y+.26*sin(pos.x*2.1+pos.z));
 ALBEDO=col*mix(vec3(.78,.83,.84),vec3(.27,.41,.29),damp);
 AO=m.r;
 ROUGHNESS=clamp(m.g-.25*damp,.23,1.);
}
