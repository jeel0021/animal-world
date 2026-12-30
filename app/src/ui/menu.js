const React = require('react');
const {ScrollView, Text, View} = require('react-native');
const {h, useTight, fill, color, row, label, round} = require('./theme');
const {command} = require('../bridge');
const {entry, settings} = require('./list');
const Popup = require('./popup');
const {Line, title} = require('./splash');

/** A narrow column on the dark side of the picture, like every menu. */
function Settings({state:s, close}) {
  return h(View, {style:{width:250, height:'100%'}},
    h(View, {style:{...row, height:48}}, round('Close settings', 'close', close, 'small'), label('Settings', {fontSize:18})),
    h(ScrollView, null, ...settings(s),
      h(Text, {key:'credits', style:{fontSize:10, color:color.dim, paddingLeft:13, paddingTop:8}},
        'Icons: Google Material Symbols and Material Design Icons (Apache 2.0), Font Awesome (CC BY 4.0), game-icons.net (CC BY 3.0).')));
}

/** The first screen. It is up at once, while the game still loads behind it. A choice made then waits for the game. */
module.exports = function Menu({state:s, settings, setSettings, choose}) {
  const loading = s.screen === 'splash';
  const start = action => { if (loading) choose(); command(action); };
  const [ask, setAsk] = React.useState(false);
  const tight = useTight();
  if (settings) return h(Settings, {state:s, close:() => setSettings(false)});
  return h(View, {style:fill},
    title(),
    h(View, {style:{position:'absolute', left:'4%', bottom:tight ? 46 : 58, width:220}},
      entry({text:'New game', main:!s.saved, immediate:true, onPress:() => s.saved ? setAsk(true) : start('new')}),
      entry({text:'Load game', main:s.saved, off:!s.saved, immediate:true, onPress:() => start('continue')}),
      entry({text:'Settings', off:loading, immediate:true, onPress:() => setSettings(true)})),
    loading && h(Line, {loading:s.loading || 0}),
    ask && h(Popup, {title:'Start a new game?', text:'Your points and finished jobs are erased when you press Play.',
      no:['Keep', 'back', () => setAsk(false)], yes:['Erase', 'new', () => { setAsk(false); start('new'); }]}));
};
