shader_type spatial;
render_mode cull_disabled;
uniform sampler2D albedo:repeat_enable,filter_linear_mipmap;
uniform sampler2D orm:repeat_enable,filter_linear_mipmap;
uniform sampler2D normal:repeat_enable,filter_linear_mipmap;
global uniform vec2 monsoon_wind;
varying vec3 p;
void vertex(){
 p=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
 if(COLOR.g>COLOR.r*1.25) VERTEX.xz+=monsoon_wind*.022*sin(TIME*1.4+p.x+p.z+p.y);
}
void fragment(){
 if(!FRONT_FACING) NORMAL=-NORMAL;
 vec3 n=normalize((INV_VIEW_MATRIX*vec4(NORMAL,0.)).xyz);
 vec3 w=pow(abs(n),vec3(4.));
 w/=max(dot(w,vec3(1.)),.001);
 vec3 tint=texture(albedo,p.zy).rgb*w.x+texture(albedo,p.xz).rgb*w.y+texture(albedo,p.xy).rgb*w.z;
 vec2 uv=p.xz+p.y*vec2(.47,.81);
 vec3 mask=texture(orm,uv).rgb;
 float patch=texture(albedo,uv*.057).r;
 vec3 base=COLOR.rgb;
 bool leaf=base.g>base.r*1.25;
 bool bark=base.r>base.g*1.35;
 if(!leaf&&!bark){
  float moss=smoothstep(.56,.87,patch*.67+tint.r*.33+.13*n.y);
  base=mix(base,vec3(.061,.10,.024),moss*.43);
 }
 ALBEDO=base*tint*(.24+patch*.64)*smoothstep(.04,.72,tint.r);
 ROUGHNESS=clamp(mask.g-(leaf?.2:(bark?0.:.095)),.42,.9);
 AO=mask.r;
 METALLIC=mask.b;
 vec3 bump=texture(normal,uv).rgb*2.-1.;
 vec3 grad=vec3(bump.x,bump.x*.47+bump.y*.81,bump.y);
 NORMAL=normalize(NORMAL+mat3(VIEW_MATRIX)*(grad-n*dot(n,grad))*.21);
 if(leaf) BACKLIGHT=ALBEDO*.56;
}
