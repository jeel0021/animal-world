const React = require('react');
const {Animated, Easing, View, Image} = require('react-native');
const {h, fill, color} = require('./theme');
const WIDTH = 220;

/** Title and loading line. MainActivity shows the picture behind them, because it is there before this code is loaded.
    The line creeps on towards the next step, so it never looks stuck while the game prepares a piece. */
module.exports = function Splash({loading}) {
  const shown = React.useRef(new Animated.Value(-WIDTH)).current;
  React.useEffect(() => {
    Animated.timing(shown, {toValue:-WIDTH * (1 - Math.min(1, loading + .2)), duration:4000,
      easing:Easing.out(Easing.quad), useNativeDriver:true}).start();
  }, [loading]);
  return h(View, {style:fill},
    h(Image, {source:require('../../assets/title.webp'), resizeMode:'contain', fadeDuration:0,
      style:{position:'absolute',top:'9%',left:'4%',width:'40%',height:'42%'}}),
    h(View, {accessible:true, accessibilityLabel:'Loading', style:{position:'absolute', bottom:'12%', left:'6%', width:WIDTH, height:3,
        borderRadius:2, overflow:'hidden', backgroundColor:color.line}},
      h(Animated.View, {style:{width:WIDTH, height:3, backgroundColor:color.marigold, transform:[{translateX:shown}]}})));
};
