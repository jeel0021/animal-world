const {Text, View} = require('react-native');
const {h, fill, color, row, label, pill} = require('./theme');

/** Our own question over the screen. `yes` and `no` are [word, icon, what happens]. */
module.exports = function Popup({title, text, yes, no}) {
  return h(View, {style:{...fill, top:-60, bottom:-60, left:-80, right:-80, backgroundColor:'#0D1011C0', alignItems:'center', justifyContent:'center', padding:92}},
    h(View, {accessibilityViewIsModal:true, style:{width:'100%', maxWidth:360, backgroundColor:color.solid, borderWidth:1,
        borderColor:color.line, borderRadius:28, padding:18, gap:12}},
      label(title, {fontSize:18, textAlign:'center'}),
      h(Text, {style:{fontSize:13, color:color.dim, textAlign:'center'}}, text),
      h(View, {style:row}, pill(no[0], no[1], no[2], {wide:true}), pill(yes[0], yes[1], yes[2], {wide:true, active:true}))));
};
