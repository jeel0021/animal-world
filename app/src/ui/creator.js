const React = require('react');
const {Image, PanResponder, Pressable, ScrollView, View} = require('react-native');
const {default:Svg, Defs, LinearGradient, Stop, Rect} = require('react-native-svg');
const {h, useTight, color, fill, row, label, round, icon, swatch} = require('./theme');
const {command} = require('../bridge');
const {portraits, clothes, wearer, women} = require('./looks');
const abilities = require('./abilities');
const TURN = Math.PI / 220;

function textLine(title, selected, onPress, children, style = {}) {
  return h(Pressable, {key:title, accessible:true, accessibilityRole:'button', accessibilityLabel:title,
    accessibilityState:{selected:!!selected}, onPress,
    style:({pressed}) => ({height:34, flexDirection:'row', alignItems:'center', gap:7, opacity:pressed ? .72 : 1, ...style})},
    h(View,{style:{width:3,height:18,borderRadius:2,backgroundColor:selected ? color.marigold : 'transparent'}}),
    children || label(title,{fontSize:13,color:selected ? color.marigold : color.cream}));
}

module.exports = function Creator({state}) {
  const tight = useTight();
  const [choice, setChoice] = React.useState({hero:state.hero + (state.skin ? ':' + state.skin : '')});
  const [filter, setFilter] = React.useState(null);
  const angle = React.useRef(0);
  const list = React.useRef(null);
  const places = React.useRef({}).current;
  const [model, skin = ''] = choice.hero.split(':');
  const who = wearer(model);
  const costumes = state.skins[model];
  const names = Object.keys(portraits).filter(name => !filter || women.includes(name) === (filter === 'Women'));
  function change(next) { setChoice(next); command('preview', next); }
  function turn(to) { angle.current = to; command('turn', to); }
  function pick(name) { change({hero:name}); turn(0); }
  function step(by) {
    const at = names.indexOf(who), next = names[at < 0 ? 0 : (at + by + names.length) % names.length];
    pick(next);
    if (list.current) list.current.scrollTo({y:Math.max(0, (places[next] || 0) - 24), animated:true});
  }
  const drag = React.useRef(null);
  if (!drag.current) {
    let from = 0;
    drag.current = PanResponder.create({onStartShouldSetPanResponder:() => true,
      onMoveShouldSetPanResponder:(_, {dx, dy}) => Math.hypot(dx, dy) > 6,
      onPanResponderGrant:() => { from = angle.current; },
      onPanResponderMove:(_, {dx}) => turn(from + dx * TURN)});
  }
  const portrait = name => h(Pressable, {key:name, accessible:true, accessibilityRole:'button', accessibilityLabel:name,
    accessibilityState:{selected:who === name}, onPress:() => pick(name),
    onLayout:({nativeEvent}) => { places[name] = nativeEvent.layout.y; },
    style:({pressed}) => ({width:'50%',height:tight ? 32 : 36,flexDirection:'row',alignItems:'center',gap:6,opacity:pressed ? .72 : 1})},
    h(View,{style:{width:3,height:18,borderRadius:2,backgroundColor:who === name ? color.marigold : 'transparent'}}),
    h(Image,{source:portraits[name],style:{width:tight ? 24 : 28,height:tight ? 24 : 28},resizeMethod:'resize',fadeDuration:0}),
    label(name,{fontSize:tight ? 11 : 12,color:who === name ? color.marigold : color.cream,flexShrink:1}));
  const cloths = () => (clothes[who] || []).map(([title, look]) => textLine(title, model === look, () => change({hero:look}), null,
    {height:tight ? 30 : 36, minWidth:62}));
  const colours = (costumes || []).map(one => h(View,{key:one.title,style:tight ? {width:32,height:32,transform:[{scale:.72}]} : undefined},
    swatch(one, skin === one.id, () => change({hero:one.id ? model + ':' + one.id : model}))));
  const stats = abilities[who];
  return h(View,{style:{...fill,flexDirection:'row'}},
    h(View,{...drag.current.panHandlers,accessibilityLabel:'Turn the hero',style:{...row,width:'46%',alignItems:'flex-end',justifyContent:'space-around'}},
      tight && label(who,{fontSize:12,color:color.marigold,position:'absolute',top:4,left:4,right:4,textAlign:'center'}),
      round('Previous hero','left',()=>step(-1)), round('Next hero','right',()=>step(1))),
    h(View,{style:{flex:1,paddingLeft:tight ? 8 : 14,paddingRight:tight ? 6 : 12,paddingVertical:0,gap:tight ? 1 : 3,backgroundColor:'transparent'}},
      h(View,{style:{...row,height:tight ? 34 : 40}},
        ...['Men','Women'].map(title => textLine(title,filter === title,()=>setFilter(filter === title ? null : title),null,{flex:1})),
        textLine('Close',false,()=>state.setup ? command('creator_back') : command('screen','phone'),null,{justifyContent:'flex-end',width:48})),
      h(ScrollView,{ref:list,key:filter || 'all',style:{flex:1,minHeight:0},contentContainerStyle:{flexDirection:'row',flexWrap:'wrap',alignContent:'flex-start'}},...names.map(portrait)),
      h(View,{style:{gap:0,paddingLeft:4}},
        label(who+'  ·  '+(state.roles[who] || stats.move)+'  ·  '+stats.move,{fontSize:11,color:color.marigold}),
        h(View,{style:{...row,gap:tight ? 6 : 10}},
          ...[['Strength',stats.power],['Speed',stats.run],['Jump',stats.jump]].map(([name,value]) =>
            h(View,{key:name,style:{flex:1,gap:2}},
              label(name,{fontSize:tight ? 9 : 11,color:color.dim}),
              h(View,{style:{height:3,borderRadius:2,backgroundColor:color.line}},
                h(View,{style:{height:3,borderRadius:2,width:Math.min(100,value/1.5*100)+'%',backgroundColor:color.cream}})))))),
      h(ScrollView,{horizontal:true,showsHorizontalScrollIndicator:false,style:{flexGrow:0},contentContainerStyle:{...row,gap:5}},...cloths(),...colours),
      textLine('Play as '+who,true,()=>command('apply',choice),
        h(React.Fragment,null,icon('hero',17),label('Play as '+who,{fontSize:tight ? 15 : 17,color:color.marigold})),
        {height:tight ? 38 : 42})))
};
