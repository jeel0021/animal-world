const React = require('react');
const {Image, View, ScrollView} = require('react-native');
const {h, color, fill, row, label, button} = require('./theme');
const {command} = require('../bridge');
const portraits = {
  Tiger:require('../../assets/Tiger.webp'), Tigress:require('../../assets/Tigress.webp'),
  Bear:require('../../assets/Bear.webp'), SheBear:require('../../assets/SheBear.webp'),
  Stag:require('../../assets/Stag.webp'), Doe:require('../../assets/Doe.webp'),
};

module.exports = function Creator({state}) {
  const [choice, setChoice] = React.useState(() => ({
    hero:state.hero, palette:state.palette, eyes:state.eyes, antlers:state.antlers,
  }));
  const angle = React.useRef(0);
  function change(update) {
    const next = {...choice, ...update};
    setChoice(next);
    command('preview', next);
  }
  function turn(step) {
    angle.current += step * Math.PI / 6;
    command('turn', angle.current);
  }
  const portrait = name => button(name,null,()=>change({hero:name}),{
    wide:true, active:choice.hero === name,
    art:h(Image,{source:portraits[name],style:{width:54,height:54},fadeDuration:0}),
  });
  const names = Object.keys(portraits);
  const tiger = ['Tiger','Tigress'].includes(choice.hero);
  const jade = choice.eyes === 'jade' ||
    (choice.eyes === 'default' && ['Tigress','SheBear','Doe'].includes(choice.hero));
  return h(View,{style:{...fill,flexDirection:'row'}},
    h(View,{style:{...row,width:'46%',alignItems:'flex-end',justifyContent:'space-around'}},
      button('Rotate left','steer_left',()=>turn(-1),{compact:true}),
      button('Rotate right','steer_right',()=>turn(1),{compact:true})),
    h(View,{style:{flex:1,backgroundColor:color.ink,padding:10,gap:6,borderRadius:18}},
      h(View,{style:row},label('CHOOSE YOUR HERO',{flex:1,fontSize:18,color:color.gold}),
        button('Close','close',()=>command('screen','phone'),{compact:true})),
      h(ScrollView,{contentContainerStyle:{gap:6}},
        h(View,{style:row},...names.slice(0,3).map(portrait)),
        h(View,{style:row},...names.slice(3).map(portrait)),
        h(View,{style:row},
          tiger && button('Outfit',null,()=>change({palette:choice.palette==='alt'?'default':'alt'}),
            {wide:true,active:choice.palette==='alt'}),
          button(jade?'Jade eyes':'Amber eyes',null,()=>change({eyes:jade?'amber':'jade'}),{wide:true}),
          choice.hero==='Stag' && button('Antlers',null,()=>change({antlers:!choice.antlers}),
            {wide:true,active:choice.antlers}))),
      button('Play as '+choice.hero,'character',()=>command('apply',choice),{active:true})));
};
