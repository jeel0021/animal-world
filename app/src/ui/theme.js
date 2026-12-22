// The whole look of the interface lives here. Rules: doc/interface.md
const h = require('react').createElement;
const {Image, View, Text, Pressable, StyleSheet} = require('react-native');
const icons = require('./icons');
const color = {glass:'#0D1011A8', solid:'#0D1011F2', line:'#FFF3E026', cream:'#FFF3E0',
  dim:'#FFF3E099', marigold:'#FFB020', press:'#FFB02040'};
const size = {small:44, normal:58, large:80};
const row = {flexDirection:'row', alignItems:'center', gap:8};
const fill = StyleSheet.absoluteFill;

const icon = (name, px) => h(Image, {source:icons[name], fadeDuration:0, style:{width:px, height:px}});

const label = (text, style) => h(Text, {style:[{fontWeight:'600', fontSize:14, color:color.cream}, style],
  numberOfLines:1}, text);

function surface(active, pressed) {
  return {backgroundColor:pressed || active ? color.press : color.glass, borderWidth:1,
    borderColor:pressed || active ? color.marigold : color.line,
    alignItems:'center', justifyContent:'center'};
}

/** Round game button. Give onPress for a tap, or onHold for a control that acts while held. */
function Round({title, glyph, onPress, onHold, big = 'normal'}) {
  const [down, setDown] = require('react').useState(false);
  const px = size[big];
  const style = {...surface(false, down), width:px, height:px, borderRadius:px / 2};
  const base = {accessible:true, accessibilityRole:'button', accessibilityLabel:title, hitSlop:4};
  const art = icon(glyph, Math.round(px * .46));
  if (onHold) {
    return h(View, {...base, style, onTouchStart:event => { setDown(true); onHold(event.nativeEvent.identifier); },
      onTouchEnd:() => setDown(false), onTouchCancel:() => setDown(false)}, art);
  }
  return h(Pressable, {...base, style, onPress, onPressIn:() => setDown(true), onPressOut:() => setDown(false)}, art);
}
const round = (title, glyph, onPress, big) => h(Round, {key:title, title, glyph, onPress, big});
const pedal = (title, glyph, onHold, big) => h(Round, {key:title, title, glyph, onHold, big});

/** Pill for menus. */
function pill(title, glyph, onPress, {active, wide, art} = {}) {
  return h(Pressable, {key:title, accessible:true, accessibilityRole:'button', accessibilityLabel:title, onPress,
    style:({pressed}) => ({...surface(active, pressed), minHeight:48, borderRadius:24, paddingHorizontal:16,
      flex:wide ? 1 : undefined, flexDirection:'row', gap:8})},
    art || (glyph && icon(glyph, 20)), label(title));
}
module.exports = {h, color, size, row, fill, label, round, pedal, pill};
