const React = require('react');
const {Animated, Easing, View, Image, StatusBar} = require('react-native');
const {h, useTight, fill, color, label} = require('./theme');
const TIPS = [
  'Every animal has its own power.',
  'Hold Guard to block. Tap it to dodge.',
  'Tap Sprint and you keep running until you let go of the stick.',
  'Your phone has the map and your missions.',
  'Press Back twice to leave. Your place is saved.',
];

/** A real in-game view, edge to edge. Android shows it before this code is loaded, so nothing jumps.
    Its left side is dark and empty, and everything to read goes there. */
const backdrop = () => h(Image, {key:'backdrop', source:{uri:'splash'}, resizeMode:'cover', fadeDuration:0, style:fill});

/** In the app the logo is the gold lettering. The tiger picture is the icon on the phone only.
 * Width and shape are both given: with only a height the picture is laid out at its full size. */
const title = () => h(View, {key:'title', style:{position:'absolute', top:'5%', left:'4%', width:'46%', aspectRatio:3}},
  h(Image, {source:require('../../assets/title.png'), resizeMode:'contain', fadeDuration:0, style:{width:'100%', height:'100%'}}));

/** A tip and a thin line along the bottom. The line creeps on towards the next step, so it never looks stuck
    while the game prepares a piece. */
function Line({loading}) {
  const tight = useTight();
  const [width, setWidth] = React.useState(0);
  const [tip, setTip] = React.useState(() => Math.floor(Math.random() * TIPS.length));
  const shown = React.useRef(new Animated.Value(0)).current;
  React.useEffect(() => {
    const timer = setInterval(() => setTip(previous => (previous + 1) % TIPS.length), 4000);
    return () => clearInterval(timer);
  }, []);
  React.useEffect(() => {
    Animated.timing(shown, {toValue:Math.min(1, loading + .2), duration:4000,
      easing:Easing.out(Easing.quad), useNativeDriver:true}).start();
  }, [loading]);
  return h(View, {key:'line', style:{position:'absolute', left:'6%', right:'6%', bottom:tight ? 10 : 18, gap:8}},
    label(TIPS[tip], {fontSize:12, fontWeight:'400', color:color.dim}),
    h(View, {accessible:true, accessibilityLabel:'Loading', onLayout:e => setWidth(e.nativeEvent.layout.width),
        style:{height:3, borderRadius:2, overflow:'hidden', backgroundColor:color.line}},
      width > 0 && h(Animated.View, {style:{width, height:3, backgroundColor:color.marigold,
        transform:[{translateX:shown.interpolate({inputRange:[0, 1], outputRange:[-width, 0]})}]}})));
}

/** After a game was chosen and until it is ready. */
function Splash({loading}) {
  return h(View, {style:fill}, h(StatusBar, {hidden:true}), backdrop(), title(), h(Line, {loading}));
}
module.exports = Splash;
Object.assign(module.exports, {Line, backdrop, title});
