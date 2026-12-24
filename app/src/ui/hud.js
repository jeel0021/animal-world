const React = require('react');
const {View} = require('react-native');
const {h, row, fill, label, control, color} = require('./theme');
const Joystick = require('./joystick');
const status = require('./status');
const {command, hold, guard, toggleSprint, watchSprint} = require('../bridge');
const act = (title, action, glyph, big, value) => control(title, glyph, () => { command(action, value); }, big);
const press = (title, glyph, key, big) => control(title, glyph, () => hold(key), big);
const corner = {position:'absolute', bottom:0};
const at = (right, bottom, child) => child && h(View, {key:child.key, style:{position:'absolute', right, bottom}}, child);

function walking(s, sprint) {
  return [
    h(View, {key:'stick', style:{...corner, left:6}}, h(Joystick)),
    at(0, 0, act('Attack', 'attack', 'attack', 'large')),
    at(92, 0, control('Jump', 'jump', () => { command('jump'); return hold('jump'); })),
    at(4, 92, control('Sprint', 'sprint', toggleSprint, 'normal', sprint)),
    // the special move of this animal, dim until it is ready again
    at(162, 0, h(View, {key:'power', style:{opacity:s.charge < 1 && s.power !== 'Fly' ? .4 : 1}}, act(s.power, 'roar', s.power.toLowerCase(), 'small'))),
    s.near && at(72, 72, act('Enter', 'enter', 'enter')),
    s.foe && at(140, 66, control('Guard', 'guard', guard)),
    status(s, 150, 212),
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
    status(s, 180, 270),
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
      h(View, {style:{flex:1, alignItems:'center'}},
        s.mission && h(View, {accessible:true, accessibilityLabel:s.mission.text + ', ' + s.mission.metres + ' metres, ' + s.mission.seconds + ' seconds',
          style:{...row, maxWidth:'100%', paddingHorizontal:14, height:32, borderRadius:16, backgroundColor:color.glass}},
          label(s.mission.text, {fontSize:12, flexShrink:1}),
          label(s.mission.metres + ' m', {fontSize:12}),
          label(s.mission.seconds + ' s', {fontSize:12, color:s.mission.seconds <= 15 ? color.marigold : color.cream}))),
      s.shop ? act(s.shop, 'shop', s.shop.toLowerCase(), 'small', s.shop) : null,
      act('Change view', 'view', 'camera', 'small'),
      act('Phone', 'screen', 'phone', 'small', 'phone')),
    ...(s.driving ? driving(s) : walking(s, sprint)));
};
