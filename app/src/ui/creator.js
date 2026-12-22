const React = require('react');
const {Image, View, ScrollView} = require('react-native');
const {h, color, fill, row, label, button} = require('./theme');
const {command} = require('../bridge');
const portraits = {
  Tiger:require('../../assets/Tiger.webp'), Tigress:require('../../assets/Tigress.webp'),
};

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
  const portrait = name => button(name,null,()=>change({hero:name}),{
    wide:true, active:choice.hero === name,
    art:h(Image,{source:portraits[name],style:{width:54,height:54},fadeDuration:0}),
  });
  const names = Object.keys(portraits);
  return h(View,{style:{...fill,flexDirection:'row'}},
    h(View,{style:{...row,width:'46%',alignItems:'flex-end',justifyContent:'space-around'}},
      button('Rotate left','steer_left',()=>turn(-1),{compact:true}),
      button('Rotate right','steer_right',()=>turn(1),{compact:true})),
    h(View,{style:{flex:1,backgroundColor:color.ink,padding:10,gap:6,borderRadius:18}},
      h(View,{style:row},label('CHOOSE YOUR HERO',{flex:1,fontSize:18,color:color.gold}),
        button('Close','close',()=>command('screen','phone'),{compact:true})),
      h(ScrollView,{contentContainerStyle:{gap:6}},
        h(View,{style:{...row,flexWrap:'wrap'}},...names.map(portrait))),
      button('Play as '+choice.hero,'character',()=>command('apply',choice),{active:true})));
};
