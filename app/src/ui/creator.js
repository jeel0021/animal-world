const React = require('react');
const {Image, PanResponder, View, ScrollView} = require('react-native');
const {h, color, fill, row, label, round, pill, icon, swatch} = require('./theme');
const {command} = require('../bridge');
const {portraits, clothes, wearer, women} = require('./looks');
const abilities = require('./abilities');
const TURN = Math.PI / 220;   // a drag of 220 dp shows the hero's back

function gifts(who) {
  const stats = abilities[who];
  const bar = (name, value) => h(View,{key:name,style:{flex:1,gap:4}},
    label(name,{fontSize:11,color:color.dim}),
    h(View,{style:{height:3,borderRadius:2,backgroundColor:color.line}},
      h(View,{style:{height:3,borderRadius:2,width:Math.min(100,value/1.5*100)+'%',backgroundColor:color.cream}})));
  return h(View,{style:{...row,gap:12,paddingHorizontal:6}},
    icon(stats.move.toLowerCase(),20),label(stats.move),
    bar('Strength',stats.power),bar('Speed',stats.run),bar('Jump',stats.jump));
}

module.exports = function Creator({state}) {
  const [choice, setChoice] = React.useState({hero:state.hero + (state.skin ? ':' + state.skin : '')});
  const [filter, setFilter] = React.useState(null);
  const angle = React.useRef(0);
  const list = React.useRef(null);
  const places = React.useRef({}).current;   // where each portrait lies in the list
  const [model, skin = ''] = choice.hero.split(':');
  const who = wearer(model);
  const costumes = state.skins[model];
  const names = Object.keys(portraits).filter(name => !filter || women.includes(name) === (filter === 'Women'));
  function change(next) {
    setChoice(next);
    command('preview', next);
  }
  function turn(to) {
    angle.current = to;
    command('turn', to);
  }
  function pick(name) {
    change({hero:name});
    turn(0);   // everyone steps in facing the player
  }
  /** The arrows walk through the names in the list and start again at its end. */
  function step(by) {
    const at = names.indexOf(who), next = names[at < 0 ? 0 : (at + by + names.length) % names.length];
    pick(next);
    if (list.current) list.current.scrollTo({y:Math.max(0, (places[next] || 0) - 40), animated:true});
  }
  const drag = React.useRef(null);
  if (!drag.current) {
    let from = 0;
    drag.current = PanResponder.create({   // takes the finger only once it slides, so the arrows keep their taps
      onStartShouldSetPanResponder:() => true,
      onMoveShouldSetPanResponder:(_, {dx, dy}) => Math.hypot(dx, dy) > 6,
      onPanResponderGrant:() => { from = angle.current; },
      onPanResponderMove:(_, {dx}) => turn(from + dx * TURN),
    });
  }
  const portrait = name => h(View,{key:name,onLayout:({nativeEvent}) => { places[name] = nativeEvent.layout.y; },
    style:{width:'48.5%',flexDirection:'row'}},pill(name,null,()=>pick(name),{
    compact:true, wide:true, active:who === name,
    art:h(Image,{source:portraits[name],style:{width:38,height:38},resizeMethod:'resize',fadeDuration:0}),
  }));
  return h(View,{style:{...fill,flexDirection:'row'}},
    h(View,{...drag.current.panHandlers,accessibilityLabel:'Turn the hero',style:{...row,width:'46%',alignItems:'flex-end',justifyContent:'space-around'}},
      round('Previous hero','left',()=>step(-1)), round('Next hero','right',()=>step(1))),
    h(View,{style:{flex:1,backgroundColor:color.solid,borderWidth:1,borderColor:color.line,padding:10,gap:6,borderRadius:28}},
      h(View,{style:row},
        ...['Men','Women'].map(title => pill(title,null,()=>setFilter(filter === title ? null : title),
          {wide:true,compact:true,active:filter === title})),
        round('Close','close',()=>command('screen','phone'),'small')),
      h(ScrollView,{ref:list,key:filter || 'all',style:{flex:1},contentContainerStyle:{...row,flexWrap:'wrap',justifyContent:'space-between',gap:5}},
        ...names.map(portrait)),
      gifts(who),
      clothes[who] && h(View,{style:row},...clothes[who].map(([title, look]) =>
        pill(title,null,()=>change({hero:look}),{wide:true,compact:true,active:model === look}))),
      costumes && h(ScrollView,{horizontal:true,showsHorizontalScrollIndicator:false,style:{flexGrow:0},contentContainerStyle:{...row,gap:10,paddingHorizontal:6}},
        ...costumes.map(one => swatch(one, skin === one.id, ()=>change({hero:one.id ? model + ':' + one.id : model})))),
      pill('Play as '+who,'hero',()=>command('apply',choice),{active:true})));
};
