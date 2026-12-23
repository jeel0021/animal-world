const React = require('react');
const {View} = require('react-native');
const {h, row, fill, color, label, control} = require('./theme');
const Joystick = require('./joystick');
const {command, hold, guard, toggleSprint, watchSprint} = require('../bridge');
const act = (title, action, glyph, big, value) => control(title, glyph, () => { command(action, value); }, big);
const press = (title, glyph, key, big) => control(title, glyph, () => hold(key), big);
const corner = {position:'absolute', bottom:0};
const at = (right, bottom, child) => child && h(View, {key:child.key, style:{position:'absolute', right, bottom}}, child);

/** Thin line for something that is running out. */
const meter = part => h(View, {style:{height:2, width:90, marginTop:4, backgroundColor:color.line}},
  h(View, {style:{height:2, width:part * 100 + '%', backgroundColor:color.marigold}}));

function walking(s, sprint) {
  return [
    h(View, {key:'stick', style:{...corner, left:6}}, h(Joystick)),
    at(0, 0, act('Attack', 'attack', 'attack', 'large')),
    at(92, 0, act('Jump', 'jump', 'jump')),
    at(4, 92, control('Sprint', 'sprint', toggleSprint, 'normal', sprint)),
    at(162, 0, act('Roar', 'roar', 'roar', 'small')),
    s.near && at(72, 72, act('Enter', 'enter', 'enter')),
    s.foe && at(140, 66, control('Guard', 'guard', guard)),
    s.grit < 1 && h(View, {key:'grit', style:{...corner, left:0, right:0, alignItems:'center'}}, meter(s.grit)),
  ];
}

function driving(s) {
  return [
    h(View, {key:'steer', style:{...row, ...corner, left:0, gap:14}},
      press('Left', 'left', 'left', 'large'), press('Right', 'right', 'right', 'large')),
    at(0, 0, press('Forward', 'gas', 'accel', 'large')),
    at(92, 0, press('Backward', 'back', 'back', 'large')),
    s.rocket && at(82, 90, press('Boost', 'boost', 'boost')),
    at(4, 92, act('Horn', 'horn', 'horn')),
    at(4, 160, act('Exit', 'enter', 'exit', 'small')),
    h(View, {key:'speed', style:{...corner, left:0, right:0, alignItems:'center'}},
      label(s.speed + ' km/h', {fontSize:20}),
      s.rocket && meter(s.heat)),
  ];
}

/** Drawing only. App.js covers the screen with one touch view, and touch.js finds the control under each finger. */
module.exports = function Hud({state:s}) {
  const [sprint, setSprint] = React.useState(false);
  React.useEffect(() => watchSprint(setSprint), []);
  return h(View, {style:fill, pointerEvents:'none'},
    h(View, {style:row},
      act('Pause', 'screen', 'pause', 'small', 'pause'),
      label(s.fps + ' FPS', {fontSize:11}),
      h(View, {style:{flex:1}}),
      act('Reset camera', 'reset', 'camera', 'small'),
      act('Phone', 'screen', 'phone', 'small', 'phone')),
    ...(s.driving ? driving(s) : walking(s, sprint)));
};
