const {View, StatusBar} = require('react-native');
const useGame = require('./src/state');
const {command} = require('./src/bridge');
const {h, fill, color, label, round} = require('./src/ui/theme');
const Splash = require('./src/ui/splash');
const Hud = require('./src/ui/hud');
const Phone = require('./src/ui/phone');
const Creator = require('./src/ui/creator');

function Pause() {
  return h(View,{style:{...fill,alignItems:'center',justifyContent:'center',gap:16}},
    label('Paused',{fontSize:22}),
    h(View,{style:{flexDirection:'row',gap:16}},
      round('Resume','play',()=>command('screen','play'),'large'),
      round('Phone','phone',()=>command('screen','phone'),'large')));
}
const screens = {play:Hud, phone:Phone, creator:Creator, pause:Pause};

module.exports = function App() {
  const {state, insets:[left,top,right,bottom], notice} = useGame();
  const Page = screens[state.screen];
  if (!Page) return h(Splash);
  const menu = state.screen === 'phone' || state.screen === 'pause';
  return h(View,{style:{flex:1},pointerEvents:'box-none'},
    menu && h(View,{style:{...fill,backgroundColor:'#0D101199'}}),
    h(View,{style:{flex:1,marginLeft:left+10,marginRight:right+10,marginTop:top+8,marginBottom:bottom+8},
    pointerEvents:'box-none'},
    h(StatusBar,{hidden:true}),
    h(Page,{state}),
    notice && h(View,{style:{position:'absolute',top:54,alignSelf:'center',backgroundColor:color.solid,
      paddingVertical:8,paddingHorizontal:16,borderRadius:20},pointerEvents:'none'},label(notice))));
};
