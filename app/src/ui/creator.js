const React = require('react');
const {Image, View, ScrollView} = require('react-native');
const {h, color, fill, row, label, round, pill, icon, swatch} = require('./theme');
const {command} = require('../bridge');
const {portraits, clothes, wearer, women} = require('./looks');
const abilities = require('./abilities');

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
  const [model, skin = ''] = choice.hero.split(':');
  const who = wearer(model);
  const costumes = state.skins[model];
  const names = Object.keys(portraits).filter(name => !filter || women.includes(name) === (filter === 'Women'));
  function change(next) {
    setChoice(next);
    command('preview', next);
  }
  function turn(step) {
    angle.current += step * Math.PI / 6;
    command('turn', angle.current);
  }
  const portrait = name => h(View,{key:name,style:{width:'48.5%',flexDirection:'row'}},pill(name,null,()=>change({hero:name}),{
    compact:true, wide:true, active:who === name,
    art:h(Image,{source:portraits[name],style:{width:38,height:38},resizeMethod:'resize',fadeDuration:0}),
  }));
  return h(View,{style:{...fill,flexDirection:'row'}},
    h(View,{style:{...row,width:'46%',alignItems:'flex-end',justifyContent:'space-around'}},
      round('Rotate left','left',()=>turn(-1)), round('Rotate right','right',()=>turn(1))),
    h(View,{style:{flex:1,backgroundColor:color.solid,borderWidth:1,borderColor:color.line,padding:10,gap:6,borderRadius:28}},
      h(View,{style:row},
        ...['Men','Women'].map(title => pill(title,null,()=>setFilter(filter === title ? null : title),
          {wide:true,compact:true,active:filter === title})),
        round('Close','close',()=>command('screen','phone'),'small')),
      h(ScrollView,{key:filter || 'all',style:{flex:1},contentContainerStyle:{...row,flexWrap:'wrap',justifyContent:'space-between',gap:5}},
        ...names.map(portrait)),
      gifts(who),
      clothes[who] && h(View,{style:row},...clothes[who].map(([title, look]) =>
        pill(title,null,()=>change({hero:look}),{wide:true,compact:true,active:model === look}))),
      costumes && h(ScrollView,{horizontal:true,showsHorizontalScrollIndicator:false,style:{flexGrow:0},contentContainerStyle:{...row,gap:10,paddingHorizontal:6}},
        ...costumes.map(one => swatch(one, skin === one.id, ()=>change({hero:one.id ? model + ':' + one.id : model})))),
      pill('Play as '+who,'hero',()=>command('apply',choice),{active:true})));
};
