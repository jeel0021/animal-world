shader_type spatial;
render_mode unshaded,cull_disabled,depth_draw_never;
uniform sampler2D grain:repeat_enable;
varying float phase;
void vertex(){
 phase=MODEL_MATRIX[3].x*4.+MODEL_MATRIX[3].z;
 MODELVIEW_MATRIX=VIEW_MATRIX*mat4(INV_VIEW_MATRIX[0],INV_VIEW_MATRIX[1],INV_VIEW_MATRIX[2],MODEL_MATRIX[3]);
 VERTEX.y+=.11*sin(TIME*1.6+phase);
}
void fragment(){
 float n=texture(grain,UV*.19+vec2(phase+TIME*.017,TIME*.07)).r;
 float r=length(UV-.5);
 ALBEDO=vec3(.68,.78,.74);
 ALPHA=(1.-smoothstep(.04,.5,r))*smoothstep(.19,.82,n)*.36;
}
