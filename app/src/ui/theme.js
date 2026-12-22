const h = require('react').createElement;
const {Image, View, Text, Pressable, StyleSheet} = require('react-native');
const atlas = require('../../assets/atlas.json');
const sheet = require('../../assets/atlas.webp');
const color = {ink:'#082F39', teal:'#105361', orange:'#FF7021', gold:'#FFB92C', cream:'#FFF1D8'};
const row = {flexDirection:'row', alignItems:'center', gap:8};
const fill = StyleSheet.absoluteFill;

function icon(name, size = 32) {
  const rect = atlas.sprites[name];
  const scale = size / rect.w;
  return h(View, {pointerEvents:'none', style:{width:size,height:size,overflow:'hidden'}},
    h(Image, {source:sheet, resizeMode:'stretch', fadeDuration:0, style:{
      position:'absolute', width:atlas.width*scale, height:atlas.height*scale,
      left:-rect.x*scale, top:-rect.y*scale,
    }}));
}

function label(text, style) {
  return h(Text, {style:[{fontWeight:'800',fontSize:15,color:color.cream},style],
    numberOfLines:1, adjustsFontSizeToFit:true}, text);
}

function button(title, glyph, onPress, options = {}) {
  const {active, compact, wide, art, touch} = options;
  const component = touch ? View : Pressable;
  const style = {...row, minHeight:50, minWidth:50, justifyContent:'center', padding:6,
    borderRadius:15, borderWidth:1.5, borderColor:active ? color.cream : '#ffffff55',
    backgroundColor:active ? color.gold : color.teal, flex:wide ? 1 : undefined,
    flexDirection:art ? 'column' : 'row', gap:art ? 1 : 4};
  return h(component, {key:title, accessible:true, accessibilityRole:'button',
    accessibilityLabel:title, ...(touch || {onPress}),
    style:touch ? style : ({pressed}) => [style, pressed && {backgroundColor:color.orange}]},
    art || (glyph && icon(glyph,compact ? 37 : 30)),
    !compact && label(title,{color:active ? color.ink : color.cream}));
}
module.exports = {h, color, row, fill, label, icon, button};
