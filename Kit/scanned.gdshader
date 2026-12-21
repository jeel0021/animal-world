shader_type spatial;
render_mode cull_disabled;
uniform sampler2D Diffuse: source_color,repeat_enable,filter_linear_mipmap_anisotropic;
uniform sampler2D nor_gl: repeat_enable,filter_linear_mipmap;
uniform sampler2D arm: repeat_enable,filter_linear_mipmap;
uniform int kind;
global uniform vec2 monsoon_wind;
varying vec3 p;
void vertex(){
 p=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
 // Lower the riverbank underneath Relay 07 and blend into the banks.
 if(kind==2){
  vec2 edge=abs(p.xz-vec2(0.,21.))-vec2(5.3,3.8);
  float apron=1.-smoothstep(0.,1.2,max(edge.x,edge.y));
  VERTEX.y-=apron*max(p.y+.18,0.);
  p.y=(MODEL_MATRIX*vec4(VERTEX,1.)).y;
 }
 if(kind==0 && COLOR.g>COLOR.r*1.25) VERTEX.xz+=monsoon_wind*.025*sin(TIME+p.z+p.x);
}
void fragment(){
 if(!FRONT_FACING)NORMAL=-NORMAL;
 vec3 n=normalize(mat3(INV_VIEW_MATRIX)*NORMAL);
 vec3 weight=pow(abs(n),vec3(5.));
 weight/=max(dot(weight,vec3(1.)),.001);
 vec3 q=p*(kind==0?.76:.48);
 vec2 a=vec2(q.z,-q.y),b=q.xz,c=vec2(q.x,-q.y);
 vec3 color=texture(Diffuse,a).rgb*weight.x+texture(Diffuse,b).rgb*weight.y+texture(Diffuse,c).rgb*weight.z;
 vec2 uv=weight.y>max(weight.x,weight.z)?b:(weight.x>weight.z?a:c);
 vec3 m=texture(arm,uv).rgb;
 vec2 bump=texture(nor_gl,uv).rg*2.-1.;
 vec3 grad=vec3(0.,-bump.y,bump.x)*weight.x+vec3(bump.x,0.,bump.y)*weight.y+vec3(bump.x,-bump.y,0.)*weight.z;
 float moss=smoothstep(.42,.91,n.y*.55+.22*sin(p.x*2.2+p.z)+.36*m.r);
 vec3 wet=kind==1?vec3(.23,.31,.38):(kind==2?vec3(.16,.23,.18):vec3(1.16,1.07,.91));
 ALBEDO=wet*color*mix(vec3(.75,.76,.7),vec3(.41,.72,.23),moss);
 if(kind==2){
  float path_z=13.5+3.*sin(p.x*.08)*smoothstep(14.,34.,abs(p.x))*(1.-smoothstep(53.,72.,p.x));
  float trail=1.-smoothstep(.42,1.67,abs(p.z-path_z)+.72*(m.r-.5)+.18*sin(p.x*1.3));
  trail*=smoothstep(6.,9.,abs(p.x))*(1.-smoothstep(72.,p.x>0.?75.:96.,abs(p.x)));
  ALBEDO=mix(ALBEDO,color*vec3(.205,.168,.119),trail*.87);
 }
 ROUGHNESS=clamp(m.g,.42,.86);
 AO=m.r;
 NORMAL=normalize(NORMAL+mat3(VIEW_MATRIX)*(grad-dot(n,grad)*n)*.65);
 if(kind==0 && COLOR.g>COLOR.r*1.25){ALBEDO=COLOR.rgb*.56;BACKLIGHT=ALBEDO*.55;}
}
