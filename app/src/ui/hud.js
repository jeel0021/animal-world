const {View} = require('react-native');
const {h, row, fill, color, label, round, pedal} = require('./theme');
const Joystick = require('./joystick');
const {command, hold, release, clear} = require('../bridge');
const tap = (title, glyph, action, big, value) => round(title, glyph, () => command(action, value), big);
const press = (title, glyph, key, big) => pedal(title, glyph, id => hold(id, key), big);
const corner = {position:'absolute', bottom:0};
const at = (right, bottom, child) => child && h(View, {key:child.key, style:{position:'absolute', right, bottom}}, child);

function walking(s) {
  return [
    h(View, {key:'stick', style:{...corner, left:6}}, h(Joystick)),
    at(0, 0, tap('Jump', 'jump', 'jump', 'large')),
    at(92, 0, tap('Roar', 'roar', 'roar')),
    s.near && at(72, 72, tap('Enter', 'enter', 'enter')),
  ];
}

function driving(s) {
  return [
    h(View, {key:'steer', style:{...row, ...corner, left:0, gap:14}},
      press('Left', 'left', 'left', 'large'), press('Right', 'right', 'right', 'large')),
    at(0, 0, press('Accelerate', 'gas', 'accel', 'large')),
    at(92, 0, press('Brake', 'brake', 'brake')),
    s.rocket && at(72, 72, press('Boost', 'boost', 'boost')),
    at(4, 92, tap('Horn', 'horn', 'horn')),
    at(4, 160, tap('Exit', 'exit', 'enter', 'small')),
    h(View, {key:'speed', pointerEvents:'none', style:{...corner, left:0, right:0, alignItems:'center'}},
      label(s.speed + ' km/h', {fontSize:20}),
      s.rocket && h(View, {style:{height:2, width:90, marginTop:4, backgroundColor:color.line}},
        h(View, {style:{height:2, width:s.heat * 100 + '%', backgroundColor:color.marigold}}))),
  ];
}

module.exports = function Hud({state:s}) {
  return h(View, {style:fill, pointerEvents:'box-none', onTouchEnd:release, onTouchCancel:clear},
    h(View, {style:row, pointerEvents:'box-none'},
      tap('Pause', 'pause', 'screen', 'small', 'pause'),
      label(s.fps + ' FPS', {fontSize:11}),
      h(View, {style:{flex:1}, pointerEvents:'none'}),
      tap('Reset camera', 'camera', 'reset', 'small'),
      tap('Phone', 'phone', 'screen', 'small', 'phone')),
    ...(s.driving ? driving(s) : walking(s)));
};
