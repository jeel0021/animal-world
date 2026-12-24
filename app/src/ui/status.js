const {Image, View} = require('react-native');
const {h, row, color, label} = require('./theme');
const {portraits, wearer} = require('./looks');
const STRIPES = 10;

/** Health as slanted tiger stripes that go out one by one. */
function stripes(part, height) {
  const lit = Math.ceil(part * STRIPES), paint = part <= .3 ? color.marigold : color.cream;
  return h(View, {style:{flexDirection:'row', gap:4}}, ...Array.from({length:STRIPES}, (_, i) =>
    h(View, {key:i, style:{width:4, height, borderRadius:2, transform:[{skewX:'-18deg'}], backgroundColor:i < lit ? paint : color.line}})));
}

/** Thin line for something that is running out. */
const line = part => h(View, {style:{height:2, width:90, backgroundColor:color.line}},
  h(View, {style:{height:2, width:part * 100 + '%', backgroundColor:color.marigold}}));

/** The slim strip between the two thumbs. left and right: the room the controls need. */
module.exports = function status(s, left, right) {
  const health = Math.round(s.grit * 100);
  return h(View, {key:'status', style:{position:'absolute', bottom:0, left, right, alignItems:'center', gap:6}},
    s.rival && h(View, {style:{...row, backgroundColor:color.glass, borderRadius:14, height:28, paddingHorizontal:12}},
      label(s.rival[0], {fontSize:11}), stripes(s.rival[1], 8)),
    s.driving && s.rocket && line(s.heat),
    h(View, {accessible:true, accessibilityLabel:'Health ' + health + ', ' + s.jobs.money + ' rupees',
        style:{...row, height:44, borderRadius:22, backgroundColor:color.glass, borderWidth:1, borderColor:color.line, paddingLeft:3, paddingRight:16}},
      h(Image, {source:portraits[wearer(s.hero)], fadeDuration:0, style:{width:36, height:36, borderRadius:18}}),
      h(View, {style:{gap:4}},
        h(View, {style:row}, stripes(s.grit, 10), label(String(health), {fontSize:13, minWidth:24})),
        h(View, {style:{...row, width:112, gap:3}},
          label(s.place, {fontSize:10, color:color.dim, flexShrink:1}),
          label('₹' + s.jobs.money, {fontSize:10}))),
      s.driving && h(View, {style:{width:1, height:22, marginLeft:4, backgroundColor:color.line}}),
      s.driving && label(s.speed + ' km/h', {fontSize:16, minWidth:62, textAlign:'right'})));
};
