const {Dimensions, View, StatusBar} = require('react-native');
const useGame = require('./src/state');
const {command, look} = require('./src/bridge');
const {screenTouch} = require('./src/touch');
const {h, fill, color, label, round} = require('./src/ui/theme');
const Splash = require('./src/ui/splash');
const Hud = require('./src/ui/hud');
const Phone = require('./src/ui/phone');
const Creator = require('./src/ui/creator');
const Island = require('./src/ui/map');

function Pause() {
  return h(View,{style:{...fill,alignItems:'center',justifyContent:'center',gap:16}},
    label('Paused',{fontSize:22}),
    h(View,{style:{flexDirection:'row',gap:16}},
      round('Resume','play',()=>command('screen','play'),'large'),
      round('Phone','phone',()=>command('screen','phone'),'large')));
}
const screens = {play:Hud, phone:Phone, map:Island, creator:Creator, pause:Pause};

// A finger that lands on no control turns the camera, on the right side of the screen.
const playTouch = screenTouch(first => {
  if (first.pageX < Dimensions.get('window').width * .4) return;
  let {pageX:x, pageY:y} = first;
  return {move:touch => {
    look(touch.pageX - x, touch.pageY - y);
    x = touch.pageX;
    y = touch.pageY;
  }};
});

module.exports = function App() {
  const {state, insets:[left,top,right,bottom], notice} = useGame();
  const Page = screens[state.screen];
  if (!Page) return h(Splash, {loading:state.loading || 0});
  const menu = state.screen === 'phone' || state.screen === 'map' || state.screen === 'pause';
  // The dark behind a menu belongs to this view: as a view of its own it was painted only as large as the buttons' area.
  return h(View,{style:{flex:1,backgroundColor:menu ? '#0D101199' : 'transparent'},collapsable:false,...(state.screen === 'play' ? playTouch : {pointerEvents:'box-none'})},
    h(View,{style:{flex:1,marginLeft:left+10,marginRight:right+10,marginTop:top+8,marginBottom:bottom+8},
    pointerEvents:'box-none'},
    h(StatusBar,{hidden:true}),
    h(Page,{state}),
    notice && h(View,{style:{position:'absolute',top:54,alignSelf:'center',backgroundColor:color.solid,
      paddingVertical:8,paddingHorizontal:16,borderRadius:20},pointerEvents:'none'},label(notice))));
};
