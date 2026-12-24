const React = require('react');
const {Image, View} = require('react-native');
const {h, row, color, label} = require('./theme');
const {portraits, wearer} = require('./looks');
const STRIPES = 10;

/** Health as slanted tiger stripes that go out one by one. */
function stripes(part, height) {
  const lit = Math.ceil(part * STRIPES), paint = part <= .3 ? color.marigold : color.cream;
  return h(View, {style:{flexDirection:'row', gap:3}}, ...Array.from({length:STRIPES}, (_, i) =>
    h(View, {key:i, style:{width:5, height, borderRadius:1.5, transform:[{skewX:'-18deg'}], backgroundColor:i < lit ? paint : color.line}})));
}

// A cream shield with a single seam for each police level.
function badges(count) {
  return h(View, {accessible:true, accessibilityLabel:'Police level ' + count,
    style:{...row, gap:3, paddingHorizontal:6, height:24, backgroundColor:color.glass, borderRadius:12}},
    ...Array.from({length:count}, (_, key) => h(View, {key, style:{width:10, height:12,
      borderWidth:1, borderColor:color.cream, borderTopLeftRadius:2, borderTopRightRadius:2,
      borderBottomLeftRadius:6, borderBottomRightRadius:6, alignItems:'center'}},
      h(View, {style:{height:5, width:1, backgroundColor:color.cream, marginTop:2}}))));
}

/** Thin line for something that is running out. */
const line = (part, paint) => h(View, {style:{height:2, width:77, borderRadius:1, backgroundColor:color.line}},
  h(View, {style:{height:2, borderRadius:1, width:part * 100 + '%', backgroundColor:paint}}));

/** A number to read at a glance, with its unit small beside it. */
const value = (number, unit) => h(View, {key:unit, accessible:true, accessibilityLabel:number + ' ' + unit,
  style:{flexDirection:'row', alignItems:'baseline', gap:3}},
  label(String(number), {fontSize:17, minWidth:30, textAlign:'right', fontVariant:['tabular-nums']}),
  label(unit, {fontSize:10, color:color.dim}));

/** The name of a place, shown for a moment on the way in. */
function Place({name}) {
  const [seen, setSeen] = React.useState(true);
  React.useEffect(() => {
    setSeen(true);
    const timer = setTimeout(() => setSeen(false), 3000);
    return () => clearTimeout(timer);
  }, [name]);
  return seen && name ? label(name, {fontSize:12, textShadowColor:color.solid, textShadowRadius:6}) : null;
}

/** The slim strip between the two thumbs. It says only what matters now: the health number appears when hurt,
 * speed in a vehicle, speed, height and wing strength in the air. left and right: the room the controls need. */
module.exports = function Status({s, left, right}) {
  const health = Math.round(s.grit * 100), {fly} = s;
  return h(View, {style:{position:'absolute', bottom:0, left, right, alignItems:'center', gap:6}},
    h(Place, {name:s.place}),
    s.rival && h(View, {style:{...row, backgroundColor:color.glass, borderRadius:12, height:24, paddingHorizontal:12}},
      label(s.rival[0], {fontSize:11}), stripes(s.rival[1], 6)),
    s.driving && s.rocket && line(s.heat, color.marigold),
    h(View, {style:row}, h(View, {accessible:!s.driving && !fly, accessibilityLabel:'Health ' + health,
        style:{...row, height:36, borderRadius:18, backgroundColor:color.glass, borderWidth:1, borderColor:color.line, paddingLeft:3, paddingRight:14}},
      h(Image, {source:portraits[wearer(s.hero)], fadeDuration:0, style:{width:28, height:28, borderRadius:14}}),
      h(View, {style:{gap:5}}, stripes(s.grit, 8), fly && line(fly.strength, fly.strength <= .3 ? color.marigold : color.cream)),
      health < 100 && label(String(health), {fontSize:13}),
      (s.driving || fly) && h(View, {style:{width:1, height:16, marginHorizontal:2, backgroundColor:color.line}}),
      s.driving && value(s.speed, 'km/h'),
      fly && value(fly.speed, 'km/h'), fly && value(fly.height, 'm')),
      s.police > 0 ? badges(s.police) : null));
};
