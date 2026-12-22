const {View} = require('react-native');
const {h, row, fill, color, label, button} = require('./theme');
const {command, hold, release, clear} = require('../bridge');
const moods = ['sunny','monsoon','night'];

function action(name, glyph, type, value) {
  return button(name, glyph, () => command(type, value), {compact:true});
}

function pedal(name, glyph, key) {
  return button(name, glyph, null, {
    compact:true, active:key === 'boost' || key === 'accel',
    touch:{onTouchStart:event => hold(event.nativeEvent.identifier, key)},
  });
}

module.exports = function Hud({state:s}) {
  const mood = s.weather === 'sunny' ? 'sun' : s.weather;
  return h(View, {style:{...fill, justifyContent:'space-between'}, pointerEvents:'box-none',
    onTouchEnd:release, onTouchCancel:clear},
    h(View, {style:row, pointerEvents:'box-none'},
      action('Pause','pause','screen','pause'),
      label(s.fps+' FPS  ·  '+s.weather.toUpperCase(), {
        backgroundColor:'#052e3dd9', borderRadius:15, padding:10, flexShrink:1,
      }),
      h(View,{style:{flex:1},pointerEvents:'none'}),
      action('Weather',mood,'weather',moods[(moods.indexOf(s.weather)+1)%3]),
      action('Reset camera','camera_reset','reset'),
      action('Phone','phone_open','screen','phone')),
    h(View, {style:{...row,alignItems:'flex-end'},pointerEvents:'box-none'},
      pedal('Left','steer_left','left'), pedal('Right','steer_right','right'),
      h(View, {style:{flex:1,alignItems:'center'},pointerEvents:'none'},
        s.driving && label(s.speed+' km/h',{backgroundColor:color.ink,padding:10,borderRadius:16}),
        s.driving && s.rocket && h(View,{style:{height:5,width:'70%',backgroundColor:color.ink}},
          h(View,{style:{height:5,width:s.heat*100+'%',backgroundColor:color.orange}}))),
      h(View,{style:{gap:7,alignItems:'flex-end'}},
        h(View,{style:row},
          s.driving ? action('Horn','horn','horn') : action('Roar','emote_roar','roar'),
          action(s.driving?'Exit':'Enter',s.driving?'exit_vehicle':'enter_vehicle','enter')),
        h(View,{style:row},
          s.driving && s.rocket && pedal('Boost','rocket_boost','boost'),
          !s.driving && action('Jump','jump','jump'),
          pedal(s.driving?'Brake':'Backwards','brake','brake'),
          pedal(s.driving?'Accelerate':'Forward','accel','accel')))));
};
