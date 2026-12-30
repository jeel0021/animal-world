// The whole look of the interface lives here. Rules: doc/interface.md
const React = require('react');
const h = React.createElement;
const {View, Text, Pressable, StyleSheet, useWindowDimensions} = require('react-native');
const {default:Svg, Path} = require('react-native-svg');
const icons = require('./icons');
const {useTouch} = require('../touch');
const color = {glass:'#0D101185', solid:'#0D1011F2', line:'#FFF3E026', cream:'#FFF3E0',
  dim:'#FFF3E099', marigold:'#FFB020', press:'#FFB02040'};
const size = {small:44, normal:58, large:80};
const row = {flexDirection:'row', alignItems:'center', gap:8};
const fill = StyleSheet.absoluteFill;

const icon = (name, px) => {
  const [viewBox, d] = icons[name] || icons.help;
  return h(Svg, {width:px, height:px, viewBox}, h(Path, {d, fill:color.cream}));
};
/** A short screen: 320 to 360 dp of height in landscape. */
const useTight = () => useWindowDimensions().height < 380;

const label = (text, style) => h(Text, {style:[{fontWeight:'600', fontSize:14, color:color.cream}, style],
  numberOfLines:1}, text);

function surface(active, pressed) {
  return {backgroundColor:pressed || active ? color.press : color.glass, borderWidth:1,
    borderColor:pressed || active ? color.marigold : color.line,
    alignItems:'center', justifyContent:'center'};
}

const disc = big => ({width:size[big], height:size[big], borderRadius:size[big] / 2});
const button = title => ({accessible:true, accessibilityRole:'button', accessibilityLabel:title});
const art = (glyph, big) => icon(glyph, Math.round(size[big] * .54));

/** Round menu button. */
function round(title, glyph, onPress, big = 'normal') {
  return h(Pressable, {key:title, ...button(title), hitSlop:4, onPressIn:onPress,
    style:({pressed}) => ({...surface(false, pressed), ...disc(big)})}, art(glyph, big));
}

/** Round button for play. It acts when the finger lands and works beside other fingers.
 * onDown may return a function to run when the finger lifts.
 * ready, 0 to 1: the button fills up from below while its move recovers. */
function Control({title, glyph, onDown, active, big, ready}) {
  const [down, setDown] = React.useState(false);
  const ref = useTouch((touch, box) => {
    setDown(true);
    const lift = onDown();
    let pressed = true;
    const end = () => {
      if (!pressed) return;
      pressed = false;
      setDown(false);
      if (lift) lift();
    };
    if (glyph !== 'jump') return {end};
    return {end, move:({pageX, pageY}) => {
      if (Math.hypot(pageX - box.x - box.width / 2, pageY - box.y - box.height / 2) > box.width / 2) end();
    }};
  });
  return h(View, {ref, ...button(title), style:{...surface(active, down), ...disc(big), overflow:'hidden'}},
    ready < 1 && h(View, {style:{position:'absolute', left:0, right:0, bottom:0, height:ready * 100 + '%', backgroundColor:color.line}}),
    h(View, {style:{opacity:ready < 1 ? .4 : 1}}, art(glyph, big)));
}
const control = (title, glyph, onDown, big = 'normal', active, ready = 1) => h(Control, {key:title, title, glyph, onDown, big, active, ready});

/** Pill for menus. */
function pill(title, glyph, onPress, {active, wide, art, compact, accessibilityLabel = title} = {}) {
  return h(Pressable, {key:title, accessible:true, accessibilityRole:'button', accessibilityLabel, accessibilityState:{selected:!!active}, onPress,
    style:({pressed}) => ({...surface(active, pressed), minHeight:compact ? 42 : 48, borderRadius:24, paddingHorizontal:compact ? 6 : 16,
      flex:wide ? 1 : undefined, flexDirection:'row', gap:8})},
    art || (glyph && icon(glyph, 20)), art ? h(Text,{numberOfLines:1,adjustsFontSizeToFit:true,minimumFontScale:.75,
      style:{fontWeight:'600',fontSize:14,color:color.cream,flexShrink:1}},title) : label(title));
}

/** Round colour button: the two cloths of a costume, half and half. A marigold dot marks one from an event. */
function swatch({title, colours:[left, right], event}, active, onPress) {
  const half = backgroundColor => h(View,{style:{flex:1,backgroundColor}});
  return h(Pressable,{key:title,...button(title),accessibilityState:{selected:active},hitSlop:5,onPress,
    style:{width:44,height:44,borderRadius:22,padding:4,borderWidth:2,borderColor:active ? color.marigold : color.line}},
    h(View,{style:{flex:1,flexDirection:'row',borderRadius:18,overflow:'hidden'}},half(left),half(right)),
    event && h(View,{style:{position:'absolute',top:-2,right:-2,width:10,height:10,borderRadius:5,backgroundColor:color.marigold}}));
}
module.exports = {h, useTight, icon, color, size, row, fill, label, round, control, pill, swatch};
