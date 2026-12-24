const React = require('react');
const {Image, ScrollView, View} = require('react-native');
const {h, fill, color, row, label, round, pill} = require('./theme');
const {command} = require('../bridge');
const {places, metresPerPixel} = require('../places.json');   // name and place in picture pixels, written by scripts/world/island.py
const WIDE = 1024, HIGH = 1536;

/** The island with the player on it, and a list of places to travel to. */
module.exports = function Island({state:s}) {
  const [high, setHigh] = React.useState(0), k = high / HIGH;
  const x = ((s.at[0] - 40) / metresPerPixel + 491) * k, y = ((s.at[2] + 20) / metresPerPixel + 684.5) * k;
  return h(View, {style:{...fill, flexDirection:'row', justifyContent:'center', gap:14}},
    h(View, {style:{height:'100%', width:WIDE * k || 1, borderRadius:20, overflow:'hidden', borderWidth:1, borderColor:color.line},
        onLayout:event => setHigh(event.nativeEvent.layout.height)},
      h(Image, {source:require('../../assets/island.jpg'), resizeMode:'stretch', fadeDuration:0, style:{width:WIDE * k, height:high}}),
      h(View, {style:{position:'absolute', left:x - 7, top:y - 7, width:14, height:14, borderRadius:7,
        backgroundColor:color.marigold, borderWidth:2, borderColor:color.solid}})),
    h(View, {style:{width:328, gap:10, padding:14, backgroundColor:color.solid, borderWidth:1, borderColor:color.line, borderRadius:28}},
      h(View, {style:row}, label('Map', {flex:1, fontSize:18, marginLeft:8}), round('Close', 'close', () => command('screen', 'play'), 'small')),
      h(ScrollView, {contentContainerStyle:{gap:8, flexDirection:'row', flexWrap:'wrap'}},
        ...places.map(([name], i) => places.findIndex(p => p[0] === name) === i && pill(name, null, () => command('go', i))))));
};
