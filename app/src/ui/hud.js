const React = require('react');
const {View, useWindowDimensions} = require('react-native');
const {default:Svg, Path, Circle} = require('react-native-svg');
const {h, row, fill, label, control, color} = require('./theme');
const Joystick = require('./joystick');
const Status = require('./status');
const {command, hold, guard, toggleSprint, watchSprint} = require('../bridge');
const {useTouch} = require('../touch');
const act = (title, action, glyph, big, value) => control(title, glyph, () => { command(action, value); }, big);
const press = (title, glyph, key, big) => control(title, glyph, () => hold(key), big);
const corner = {position:'absolute', bottom:0};
const at = (right, bottom, child) => child && h(View, {key:child.key, style:{position:'absolute', right, bottom}}, child);

function ZoomButton({symbol, direction}) {
  const ref = useTouch(() => { command('telescope_zoom', direction); });
  return h(View, {ref, accessible:true, accessibilityRole:'button', accessibilityLabel:direction > 0 ? 'Zoom in' : 'Zoom out',
    style:{width:48,height:48,borderRadius:24,borderWidth:1,borderColor:color.line,
      backgroundColor:color.glass,alignItems:'center',justifyContent:'center'}},
    label(symbol, {fontSize:28,lineHeight:32}));
}

function Eyepiece({zoom}) {
  const {width, height} = useWindowDimensions();
  const x = width / 2, y = height / 2, r = Math.min(height * .43, width * .37);
  const hole = `M0 0 H${width} V${height} H0 Z M${x+r} ${y} A${r} ${r} 0 1 0 ${x-r} ${y} A${r} ${r} 0 1 0 ${x+r} ${y} Z`;
  const marks = `M${x-r*.13} ${y} H${x-r*.03} M${x+r*.03} ${y} H${x+r*.13} M${x} ${y-r*.13} V${y-r*.03} M${x} ${y+r*.03} V${y+r*.13}`;
  return h(View, {style:fill, pointerEvents:'none'},
    h(Svg, {width, height, style:fill, pointerEvents:'none'},
      h(Path, {d:hole, fill:'#030506F7', fillRule:'evenodd'}),
      h(Circle, {cx:x,cy:y,r:r+5,fill:'none',stroke:'#FFF3E025',strokeWidth:9}),
      h(Circle, {cx:x,cy:y,r,fill:'none',stroke:'#FFF3E092',strokeWidth:2}),
      h(Circle, {cx:x,cy:y,r:r-5,fill:'none',stroke:'#FFF3E026',strokeWidth:5}),
      h(Path, {d:marks,fill:'none',stroke:'#FFF3E0B0',strokeWidth:1}),
      h(Circle, {cx:x,cy:y,r:1.5,fill:'#FFF3E0B0'})),
    h(View, {style:{position:'absolute',bottom:8,alignSelf:'center',alignItems:'center',gap:3}},
      label(zoom + 'x', {fontSize:14,color:color.marigold}),
      h(View, {style:{flexDirection:'row',gap:5}},
        ...[1,2,4,8].map(level => h(View, {key:level,
          style:{width:28,height:3,borderRadius:2,backgroundColor:level <= zoom ? color.marigold : color.dim}})))));
}

/** The special move of this animal. It fills up until it is ready again. A bird in the air lands with it. */
function special(s) {
  const title = s.fly && !s.fly.folded ? 'Land' : s.power;
  return control(title, title.toLowerCase(), () => { command('roar'); }, 'small', false, s.power === 'Fly' ? 1 : s.charge);
}

function walking(s, sprint) {
  return [
    h(View, {key:'stick', style:{...corner, left:6}}, h(Joystick)),
    !s.swim && at(0, 0, act('Punch', 'attack', 'attack', 'large')),
    at(92, 0, s.fly ? press('Climb', 'climb', 'jump') : control('Jump', 'jump', () => { command('jump'); return hold('jump'); })),
    at(4, 92, control('Sprint', 'sprint', toggleSprint, 'normal', sprint)),
    (!s.swim || s.power === 'Fly') && at(162, 0, special(s)),
    s.near && at(72, 72, act('Enter', 'enter', 'enter')),
    s.telescope && at(72, s.near ? 142 : 72,
      h(View, {key:'telescope', style:{alignItems:'center'}},
        act('Look', 'telescope', 'camera', 'small'),
        label('Look', {fontSize:11, color:color.cream}))),
    s.throwable && at(4, 166,
      h(View, {key:'throw', style:{alignItems:'center'}},
        act('Throw', 'throw', 'attack', 'small'),
        label('Throw', {fontSize:11, color:color.cream}))),
    s.seat_near && at(72, s.near && s.telescope ? 210 : s.near || s.telescope ? 142 : 72,
      h(View, {key:'sit', style:{alignItems:'center'}},
        act('Sit', 'sit', 'enter', 'small'),
        label('Sit', {fontSize:11, color:color.cream}))),
    s.foe && !s.swim && at(140, 66, control('Guard', 'guard', guard)),
    h(Status, {key:'status', s, left:150, right:212}),
  ];
}

function driving(s) {
  return [
    h(View, {key:'steer', style:{...row, ...corner, left:0, gap:14}},
      press('Left', 'left', 'left', 'large'), press('Right', 'right', 'right', 'large')),
    at(0, 0, press('Forward', 'gas', 'accel', 'large')),
    at(92, 0, press('Backward', 'back', 'back', 'large')),
    at(184, 0, press('Brake', 'brake', 'brake', 'large')),
    s.rocket && at(82, 90, press('Boost', 'boost', 'boost')),
    at(4, 92, act('Horn', 'horn', 'horn')),
    at(4, 160, act('Exit', 'enter', 'exit', 'small')),
    h(Status, {key:'status', s, left:180, right:270}),
  ];
}

function seated(s) {
  return [
    h(View, {key:'stick', style:{...corner, left:6}}, h(Joystick)),
    at(0, 0, h(View, {key:'stand', style:{alignItems:'center'}},
      act('Stand', 'sit', 'enter', 'small'),
      label('Stand', {fontSize:11, color:color.cream}))),
    h(Status, {key:'status', s, left:150, right:212}),
  ];
}

/** Drawing only. App.js covers the screen with one touch view, and touch.js finds the control under each finger. */
module.exports = function Hud({state:s}) {
  const [sprint, setSprint] = React.useState(false);
  React.useEffect(() => watchSprint(setSprint), []);
  if (s.looking) return h(View, {style:fill, pointerEvents:'none'},
    h(Eyepiece, {zoom:s.zoom || 1}),
    h(View, {style:{position:'absolute', top:12, right:16}},
      h(View, {style:{alignItems:'center'}},
        act('Stop looking', 'telescope', 'back', 'small'),
        label('Stop looking', {fontSize:11, color:color.cream}))),
    h(View, {style:{position:'absolute',right:16,top:'37%',gap:18}},
      h(ZoomButton,{key:'zoom-in',symbol:'+',direction:1}),
      h(ZoomButton,{key:'zoom-out',symbol:'−',direction:-1})));
  return h(View, {style:fill, pointerEvents:'none'},
    h(View, {style:row},
      act('Pause', 'screen', 'pause', 'small', 'pause'),
      label(s.fps + ' FPS', {fontSize:10, color:color.dim}),
      h(View, {style:{flex:1, alignItems:'center'}},
        s.mission && h(View, {accessible:true, accessibilityLabel:s.mission.text + ', ' + s.mission.metres + ' metres, ' + s.mission.seconds + ' seconds',
          style:{...row, maxWidth:'100%', paddingHorizontal:14, height:32, borderRadius:16, backgroundColor:color.glass}},
          label(s.mission.text, {fontSize:12, flexShrink:1}),
          label(s.mission.metres + ' m', {fontSize:12}),
          label(s.mission.seconds + ' s', {fontSize:12, color:s.mission.seconds <= 15 ? color.marigold : color.cream}))),
      s.shop ? act(s.shop, 'shop', s.shop.toLowerCase(), 'small', s.shop) : null,
      act('Change view', 'view', 'camera', 'small'),
      act('Phone', 'screen', 'phone', 'small', 'phone')),
    ...(s.seated ? seated(s) : s.driving ? driving(s) : walking(s, sprint)));
};
