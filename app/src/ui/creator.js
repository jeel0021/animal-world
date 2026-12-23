const React = require('react');
const {Image, View, ScrollView} = require('react-native');
const {h, color, fill, row, label, round, pill} = require('./theme');
const {command} = require('../bridge');
const portraits = {
  Tiger:require('../../assets/Tiger.webp'), Tigress:require('../../assets/Tigress.webp'),
  Bear:require('../../assets/Bear.webp'), SheBear:require('../../assets/SheBear.webp'),
  Stag:require('../../assets/Stag.webp'), Doe:require('../../assets/Doe.webp'),
};

// the first of each list is the hero's own look, the others are models with other clothes
const clothes = {Tiger:[['Jacket','Tiger'],['Kurta','TigerKurta']], Tigress:[['Coat','Tigress'],['Zip jacket','TigressJacket']]};
const wearer = look => Object.keys(clothes).find(name => clothes[name].some(([, model]) => model === look)) || look;

module.exports = function Creator({state}) {
  const [choice, setChoice] = React.useState({hero:state.hero});
  const angle = React.useRef(0);
  function change(next) {
    setChoice(next);
    command('preview', next);
  }
  function turn(step) {
    angle.current += step * Math.PI / 6;
    command('turn', angle.current);
  }
  const portrait = name => h(View,{key:name,style:{width:'48.5%',flexDirection:'row'}},pill(name,null,()=>change({hero:name}),{
    wide:true, active:wearer(choice.hero) === name,
    art:h(Image,{source:portraits[name],style:{width:44,height:44},fadeDuration:0}),
  }));
  const names = Object.keys(portraits), who = wearer(choice.hero);
  return h(View,{style:{...fill,flexDirection:'row'}},
    h(View,{style:{...row,width:'46%',alignItems:'flex-end',justifyContent:'space-around'}},
      round('Rotate left','left',()=>turn(-1)), round('Rotate right','right',()=>turn(1))),
    h(View,{style:{flex:1,backgroundColor:color.solid,borderWidth:1,borderColor:color.line,padding:14,gap:10,borderRadius:28}},
      h(View,{style:row},label('Hero',{flex:1,fontSize:18,marginLeft:8}),
        round('Close','close',()=>command('screen','phone'),'small')),
      h(ScrollView,{contentContainerStyle:{gap:6}},
        h(View,{style:{...row,flexWrap:'wrap'}},...names.map(portrait))),
      clothes[who] && h(View,{style:row},...clothes[who].map(([title, model]) =>
        pill(title,null,()=>change({hero:model}),{wide:true, active:choice.hero === model}))),
      pill('Play as '+who,'hero',()=>command('apply',choice),{active:true})));
};
