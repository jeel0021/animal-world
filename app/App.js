const {View, StatusBar} = require('react-native');
const useGame = require('./src/state');
const {command} = require('./src/bridge');
const {h, fill, color, label, button} = require('./src/ui/theme');
const Splash = require('./src/ui/splash');
const Hud = require('./src/ui/hud');
const Phone = require('./src/ui/phone');
const Creator = require('./src/ui/creator');

function Pause() {
  return h(View,{style:{...fill,backgroundColor:'#082f39b0',alignItems:'center',justifyContent:'center',gap:18}},
    label('PAUSED',{fontSize:28,color:color.gold}),
    button('Resume','back',()=>command('screen','play'),{active:true}),
    button('Phone','phone_open',()=>command('screen','phone')));
}
const screens = {play:Hud, phone:Phone, creator:Creator, pause:Pause};

module.exports = function App() {
  const {state, insets:[left,top,right,bottom], notice} = useGame();
  const Page = screens[state.screen];
  if (!Page) return h(Splash);
  return h(View,{style:{flex:1,marginLeft:left+10,marginRight:right+10,marginTop:top+8,marginBottom:bottom+8},
    pointerEvents:'box-none'},
    h(StatusBar,{hidden:true}),
    h(Page,{state}),
    notice && h(View,{style:{position:'absolute',top:54,alignSelf:'center',backgroundColor:color.ink,
      padding:10,borderRadius:16},pointerEvents:'none'},label(notice)));
};
