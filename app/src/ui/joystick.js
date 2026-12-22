const React = require('react');
const {Animated, View} = require('react-native');
const {h, color} = require('./theme');
const {moveStick} = require('../bridge');
const {useTouch} = require('../touch');
const SIZE = 132, KNOB = 54, REACH = (SIZE - KNOB) / 2;

/** Push a little to walk, push further to run. */
module.exports = function Joystick() {
  const knob = React.useRef(new Animated.ValueXY()).current;
  const ref = useTouch((first, box) => {
    function move(touch) {
      let x = (touch.pageX - box.x) / REACH - SIZE / 2 / REACH, y = (touch.pageY - box.y) / REACH - SIZE / 2 / REACH;
      const far = Math.max(1, Math.hypot(x, y));
      x /= far; y /= far;
      knob.setValue({x:x * REACH, y:y * REACH});
      moveStick({x, y});
    }
    move(first);
    return {move, end:() => { knob.setValue({x:0, y:0}); moveStick(null); }};
  });
  return h(View, {ref, accessible:true, accessibilityLabel:'Move', style:{width:SIZE, height:SIZE, borderRadius:SIZE / 2,
      backgroundColor:'#0D101166', borderWidth:1, borderColor:color.line, alignItems:'center', justifyContent:'center'}},
    h(Animated.View, {pointerEvents:'none', style:{width:KNOB, height:KNOB, borderRadius:KNOB / 2,
      backgroundColor:'#FFF3E033', borderWidth:1, borderColor:color.dim, transform:knob.getTranslateTransform()}}));
};
