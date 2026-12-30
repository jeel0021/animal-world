const React = require('react');
const {BackHandler, Dimensions, View, StatusBar} = require('react-native');
const useGame = require('./src/state');
const {command, look} = require('./src/bridge');
const {screenTouch} = require('./src/touch');
const {h, fill, color, label} = require('./src/ui/theme');
const {entry, scrim} = require('./src/ui/list');
const Splash = require('./src/ui/splash');
const {backdrop} = Splash;
const Hud = require('./src/ui/hud');
const Phone = require('./src/ui/phone');
const Creator = require('./src/ui/creator');
const Island = require('./src/ui/map');
const Menu = require('./src/ui/menu');
const Popup = require('./src/ui/popup');
const TWICE = 2000;   // ms in which a second Back asks about leaving

function Pause() {
  return h(View,{style:{width:220,height:'100%',justifyContent:'center'}},
    h(View,{style:{paddingLeft:13,paddingBottom:8}},label('Paused',{fontSize:13,color:color.dim})),
    entry({text:'Resume',main:true,immediate:true,onPress:()=>command('screen','play')}),
    entry({text:'Phone',immediate:true,onPress:()=>command('screen','phone')}),
    entry({text:'Main menu',immediate:true,onPress:()=>command('screen','menu')}));
}
const screens = {menu:Menu, play:Hud, phone:Phone, map:Island, creator:Creator, pause:Pause};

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

const telescopeFingers = new Map();
let pinchSpan = 0;
const span = () => {
  const [a, b] = [...telescopeFingers.values()];
  return a && b ? Math.hypot(a.x - b.x, a.y - b.y) : 0;
};
const telescopeTouch = screenTouch(first => {
  const id = first.identifier;
  telescopeFingers.set(id, {x:first.pageX, y:first.pageY});
  if (telescopeFingers.size === 2) pinchSpan = span();
  return {
    move:touch => {
      const previous = telescopeFingers.get(id);
      if (!previous) return;
      telescopeFingers.set(id, {x:touch.pageX, y:touch.pageY});
      if (telescopeFingers.size > 1) {
        const distance = span();
        if (pinchSpan > 0 && distance > pinchSpan * 1.32) {
          command('telescope_zoom', 1);
          pinchSpan = distance;
        } else if (pinchSpan > 0 && distance < pinchSpan / 1.32) {
          command('telescope_zoom', -1);
          pinchSpan = distance;
        }
      } else look(touch.pageX - previous.x, touch.pageY - previous.y);
    },
    end:() => { telescopeFingers.delete(id); pinchSpan = span(); },
  };
});

/** One Back goes one step back. A second one soon after asks whether to leave the game. */
function useBack(state, say, settings, setSettings) {
  const [ask, setAsk] = React.useState(null);   // the screen the question was opened from
  const last = React.useRef({time:0});   // the last Back, and the screen it was pressed on
  const stay = () => {
    if (ask === 'play') command('screen', 'play');
    setAsk(null);
  };
  React.useEffect(() => {
    const listener = BackHandler.addEventListener('hardwareBackPress', () => {
      const {screen} = state, now = Date.now(), {time, screen:first} = last.current, twice = now - time < TWICE;
      last.current = {time:now, screen};
      if (screen === 'splash') return true;
      if (state.looking) { command('telescope'); return true; }
      if (ask) stay();
      else if (twice) {
        last.current = {time:0};
        setAsk(first);   // where the player was before the two presses
        if (first === 'play') command('screen', 'pause');   // nothing moves while we ask
      } else if (screen === 'menu') {
        if (settings) setSettings(false);
        else say('Press Back again to leave', 2);
      } else if (screen === 'creator') command('creator_back');
      else command('screen', screen === 'play' ? 'pause' : 'play');
      return true;
    });
    return () => listener.remove();
  }, [state.screen, state.looking, ask, settings]);
  return ask && h(Popup, {title:'Leave the game?', text:'Your place is saved.',
    no:['Stay', 'back', stay], yes:['Leave', 'quit', () => command('quit')]});
}

module.exports = function App() {
  const {state, insets:[left,top,right,bottom], notice, say} = useGame();
  React.useEffect(() => { if (!state.looking) { telescopeFingers.clear(); pinchSpan = 0; } }, [state.looking]);
  const [settings, setSettings] = React.useState(false);
  const question = useBack(state, say, settings, setSettings);
  const [chosen, setChosen] = React.useState(false);   // New game or Load game was pressed while the game still loaded
  const starting = state.screen === 'splash' || (chosen && state.screen === 'menu');
  React.useEffect(() => { if (!starting) setChosen(false); }, [starting]);
  if (starting && chosen) return h(Splash, {loading:state.loading || 0});
  const Page = screens[starting ? 'menu' : state.screen];
  return h(View,{style:{flex:1},collapsable:false,...(state.screen === 'play' ? state.looking ? telescopeTouch : playTouch : {pointerEvents:'box-none'})},
    Page === Menu && backdrop(),   // these two go outside the margins, edge to edge
    (Page === Phone || Page === Pause) && scrim(),
    state.screen === 'creator' && h(View,{pointerEvents:'none',style:{position:'absolute',left:'46%',right:0,top:0,bottom:0,backgroundColor:'#171A1B'}}),
    h(View,{style:state.screen === 'map' || state.looking ? {flex:1} : {flex:1,marginLeft:left+10,marginRight:right+10,marginTop:top+8,marginBottom:bottom+8},
    pointerEvents:'box-none'},
    h(StatusBar,{hidden:true}),
    h(Page,{state, settings, setSettings, insets:[left,top,right,bottom], choose:() => setChosen(true)}),
    notice && h(View,{style:{position:'absolute',top:54,alignSelf:'center',backgroundColor:color.solid,
      paddingVertical:8,paddingHorizontal:16,borderRadius:20},pointerEvents:'none'},label(notice))),
    question);
};
