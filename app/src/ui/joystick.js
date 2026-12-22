const React = require('react');
const {Animated, View} = require('react-native');
const {h, color} = require('./theme');
const {steerStick} = require('../bridge');
const SIZE = 132, KNOB = 54, REACH = (SIZE - KNOB) / 2;

/** Push a little to walk, push further to run. The root view releases it with every other finger. */
module.exports = function Joystick() {
  const knob = React.useRef(new Animated.ValueXY()).current;
  const origin = React.useRef(null);
  const moved = React.useRef((x, y) => knob.setValue({x:x * REACH, y:y * REACH})).current;
  function aim(touch) {
    let x = (touch.pageX - origin.current.x) / REACH, y = (touch.pageY - origin.current.y) / REACH;
    const far = Math.max(1, Math.hypot(x, y));
    steerStick(touch.identifier, x / far, y / far, moved);
  }
  return h(View, {accessible:true, accessibilityLabel:'Move', style:{width:SIZE, height:SIZE, borderRadius:SIZE / 2,
      backgroundColor:'#0D101166', borderWidth:1, borderColor:color.line, alignItems:'center', justifyContent:'center'},
    onTouchStart:({nativeEvent:t}) => {
      if (t.touches.length && origin.current && origin.current.id !== t.identifier
        && t.touches.some(other => other.identifier === origin.current.id)) return;
      origin.current = {id:t.identifier, x:t.pageX - t.locationX + SIZE / 2, y:t.pageY - t.locationY + SIZE / 2};
      aim(t);
    },
    onTouchMove:({nativeEvent}) => {
      const touch = nativeEvent.changedTouches.find(t => origin.current && t.identifier === origin.current.id);
      if (touch) aim(touch);
    }},
    h(Animated.View, {pointerEvents:'none', style:{width:KNOB, height:KNOB, borderRadius:KNOB / 2,
      backgroundColor:'#FFF3E033', borderWidth:1, borderColor:color.dim, transform:knob.getTranslateTransform()}}));
};
