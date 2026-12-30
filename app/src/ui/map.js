const React = require('react');
const {Image, Pressable, ScrollView, View} = require('react-native');
const {default:Svg, Defs, LinearGradient, Stop, Rect} = require('react-native-svg');
const {h, fill, color, row, label, round} = require('./theme');
const {command} = require('../bridge');
const {entry} = require('./list');
const {places, metresPerPixel} = require('../places.json');   // name and place in map units, written by scripts/world/island.py
const WIDE = 1024, HIGH = 1536, NEAR = 2.4;   // the drawn map in map units, and the largest zoom in dp for one of them
const names = places.filter(([name], i) => places.findIndex(p => p[0] === name) === i);
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));

const around = ({left, top}, width, height) => ({left:left - width / 2, top:top - height / 2, width, height});

/** Middle of the fingers and their distance. */
const grip = touches => {
  const [a, b = a] = touches;
  return {x:(a.pageX + b.pageX) / 2, y:(a.pageY + b.pageY) / 2, wide:Math.hypot(a.pageX - b.pageX, a.pageY - b.pageY), count:touches.length};
};

/** The game's own map: drag to move, two fingers to zoom. Drawn by scripts/world/game_map.py. */
function Chart({at, yaw, jobs, mission}) {
  const me = [(at[0] - 40) / metresPerPixel + 491, (at[2] + 20) / metresPerPixel + 684.5];
  const [box, setBox] = React.useState(null);
  const [view, setView] = React.useState({x:me[0], y:me[1], k:0});   // the map place in the middle, and the zoom
  const last = React.useRef(null);
  const keep = ({x, y, k}) => {
    k = clamp(k, Math.max(box.width / WIDE, box.height / HIGH), NEAR);
    const side = (v, all, seen) => seen >= all ? all / 2 : clamp(v, seen / 2, all - seen / 2);
    return {x:side(x, WIDE, box.width / k), y:side(y, HIGH, box.height / k), k};
  };
  const move = ({nativeEvent:{touches}}) => {
    if (!touches.length) return;
    const now = grip(touches), was = last.current;
    last.current = now;
    if (!was || was.count !== now.count) return;
    setView(v => keep({x:v.x - (now.x - was.x) / v.k, y:v.y - (now.y - was.y) / v.k, k:v.k * (was.wide > 20 ? now.wide / was.wide : 1)}));
  };
  const shown = box && keep(view.k ? view : {...view, k:Math.max(box.width / WIDE, box.height / HIGH)});
  const on = (x, y) => ({left:box.width / 2 + (x - shown.x) * shown.k, top:box.height / 2 + (y - shown.y) * shown.k});
  return h(View, {style:{flex:1, overflow:'hidden', backgroundColor:'#265C7A'},
      accessibilityLabel:'Island map', onLayout:event => { const {width, height} = event.nativeEvent.layout; setBox({width, height}); setView(v => ({...v, k:v.k || width / WIDE})); },
      onStartShouldSetResponder:() => false,
      onTouchStart:event => { last.current = grip(event.nativeEvent.touches); },
      onMoveShouldSetResponder:event => !!last.current && Math.hypot(event.nativeEvent.touches[0]?.pageX - last.current.x, event.nativeEvent.touches[0]?.pageY - last.current.y) > 6,
      onResponderGrant:event => { last.current = grip(event.nativeEvent.touches); },
      onResponderMove:move, onResponderRelease:() => { last.current = null; }},
    shown && h(Image, {source:require('../../assets/island.jpg'), resizeMode:'stretch', fadeDuration:0,
      style:{position:'absolute', ...on(0, 0), width:WIDE * shown.k, height:HIGH * shown.k}}),
    shown && shown.k > .4 && names.map(([name, x, y], index) => h(Pressable, {key:name, accessibilityRole:'button',accessibilityLabel:name + ' on the map',   // the list has the plain name
      onPress:() => command('go',places.findIndex(p=>p[0]===name)), style:{position:'absolute', ...around(on(x, y), 140, 22)}},
      label(name, {textAlign:'center', fontSize:11, textShadowColor:'#0D1011', textShadowRadius:6}))),
    shown && [...jobs.list.filter(j => !j.done && j.id !== mission?.id), ...(mission ? [mission] : [])].map(j => {
      const goal = j === mission, size = goal ? 16 : 11;
      const xy = on((j.x - 40) / metresPerPixel + 491, (j.z + 20) / metresPerPixel + 684.5);
      return h(View, {key:j.id, pointerEvents:'none', accessible:true, accessibilityLabel:goal ? j.text : j.title,
        style:{position:'absolute', ...around(xy, size, size), transform:[{rotate:'45deg'}], borderRadius:3,
          borderWidth:1, borderColor:color.solid, backgroundColor:goal ? color.marigold : color.cream}});
    }),
    shown && h(View, {pointerEvents:'none', style:{position:'absolute', ...around(on(...me), 26, 26)}},
      h(View, {style:{flex:1, borderRadius:13, backgroundColor:color.solid, borderWidth:1, borderColor:color.cream, alignItems:'center', justifyContent:'center',
          transform:[{rotate:-yaw + 'deg'}]}},
        h(View, {style:{width:0, height:0, borderLeftWidth:6, borderRightWidth:6, borderBottomWidth:13, borderLeftColor:'transparent', borderRightColor:'transparent',
          borderBottomColor:color.marigold, marginBottom:3}}))));
}

/** The map over the whole display, and a list of places to travel to on a dark side of it. */
module.exports = function Island({state:s, insets:[, top, right, bottom]}) {
  const placeEntries = names.map(([name]) => entry({text:name, onPress:() => command('go', places.findIndex(p => p[0] === name))}));
  const wide = 340 + right;
  return h(View, {style:fill},
    h(Chart, {at:s.at, yaw:s.yaw || 0, jobs:s.jobs, mission:s.mission}),
    h(View,{pointerEvents:'none',style:{position:'absolute',top:0,bottom:0,right:0,width:wide}},
      h(Svg,{width:'100%',height:'100%'},h(Defs,null,h(LinearGradient,{id:'map-scrim',x1:'0',y1:'0',x2:String(wide),y2:'0',gradientUnits:'userSpaceOnUse'},
        h(Stop,{offset:'0',stopColor:'#0D1011',stopOpacity:'0'}),h(Stop,{offset:String(120/wide),stopColor:'#0D1011',stopOpacity:'.9'}),
        h(Stop,{offset:'1',stopColor:'#0D1011',stopOpacity:'.9'}))),
        h(Rect,{width:'100%',height:'100%',fill:'url(#map-scrim)'}))),
    h(View,{style:{position:'absolute',top:top+8,bottom:bottom+8,right:right+10,width:220}},
      h(View,{style:{...row,height:44}},label('Map',{flex:1,fontSize:17}),round('Close','close',()=>command('screen','play'),'small')),
      h(ScrollView,{style:{flex:1},contentContainerStyle:{paddingTop:2}}, ...placeEntries)));
};
