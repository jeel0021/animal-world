// The one look of every menu: words on a dark side of the picture, no boxes. Rules: doc/interface.md
const React = require('react');
const {Pressable, View} = require('react-native');
const {default:Svg, Defs, LinearGradient, Stop, Rect} = require('react-native-svg');
const {h, useTight, icon, fill, color, label} = require('./theme');
const {command, report} = require('../bridge');

/** Darkness from the left edge that fades out, so words can be read and the game stays in view. */
const scrim = () => h(View, {key:'scrim', style:fill, pointerEvents:'none'},
  h(Svg, {width:'100%', height:'100%'},
    h(Defs, null, h(LinearGradient, {id:'scrim', x1:'0', y1:'0', x2:'580', y2:'0', gradientUnits:'userSpaceOnUse'},
      ...[[0, .95], [.64, .84], [1, 0]].map(([offset, opacity]) =>   // as wide as two columns, on any screen
        h(Stop, {key:offset, offset:String(offset), stopColor:'#0D1011', stopOpacity:String(opacity)})))),
    h(Rect, {width:'100%', height:'100%', fill:'url(#scrim)'})));

/** One line of a menu. The chosen or likeliest one is marigold with a mark beside it. Greyed out when there is nothing
 * to do with it. main makes it large, value stands dim behind the words. */
function Entry({text, name = text, glyph, value, onPress, main, chosen, off, immediate}) {
  const tight = useTight();
  const marked = main || chosen;
  return h(Pressable, {accessible:true, accessibilityRole:'button', accessibilityLabel:name,
    accessibilityState:{disabled:!!off, selected:!!chosen}, onPressIn:!off && immediate ? onPress : undefined,
    onPress:!off && !immediate ? onPress : undefined,
    style:{alignSelf:'stretch', height:tight ? 38 : 44, flexDirection:'row', alignItems:'center', gap:10, opacity:off ? .35 : 1}},
    ({pressed}) => {
      const lit = marked || pressed;
      return [
        h(View, {key:'mark', style:{width:3, height:20, borderRadius:2, backgroundColor:lit ? color.marigold : 'transparent'}}),
        glyph && h(View, {key:'glyph', style:{opacity:lit ? 1 : .7}}, icon(glyph, 18)),
        h(React.Fragment, {key:'text'}, label(text, {fontSize:main ? (tight ? 21 : 24) : (tight ? 15 : 17),
          color:lit ? color.marigold : color.cream})),
        value && h(React.Fragment, {key:'value'}, label(value, {fontSize:12, color:color.dim}))];
    });
}
const entry = props => h(Entry, {key:props.name || props.text, ...props});
const caption = text => h(View, {key:text, style:{paddingLeft:13, paddingTop:4}}, label(text, {fontSize:11, color:color.dim}));

/** Graphics, audio and help, the same in the main menu and on the phone. */
function settings(s) {
  const toggle = (text, on, action) => entry({text, glyph:on ? action : undefined, value:on ? 'On' : 'Off', chosen:on,
    onPress:() => command(action, !on)});
  return [
    caption('Graphics'),
    ...['Low', 'Medium', 'High'].map((text, i) => entry({text, chosen:s.quality === i, onPress:() => command('quality', i)})),
    caption('Audio'),
    toggle('Music', s.music, 'music'),
    toggle('Sound', s.sound, 'sound'),
    caption('Help'),
    entry({text:'Report a problem', name:'Report', onPress:report}),
  ];
}
module.exports = {scrim, entry, caption, settings};
