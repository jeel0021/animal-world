const {View, ScrollView} = require('react-native');
const {h, fill, color, row, label, button} = require('./theme');
const {command} = require('../bridge');

module.exports = function Phone({state:s}) {
  const item = (name, glyph, type, value, active) =>
    button(name, glyph, () => command(type,value), {wide:true,active});
  const line = (...items) => h(View,{style:row},...items);
  return h(View,{style:{...fill,backgroundColor:'#06262b88',alignItems:'center',justifyContent:'center'}},
    h(View,{style:{backgroundColor:color.ink,borderRadius:22,padding:12,width:'93%',maxWidth:620,maxHeight:'100%',gap:8}},
      line(label('JUNGLE CITY',{color:color.gold,flex:1,fontSize:20}),
        item('Hero','character','screen','creator'),
        button('Close','close',()=>command('screen','play'),{compact:true})),
      h(ScrollView,{contentContainerStyle:{gap:8}},
        line(item('Bike','motorcycle','spawn','motorcycle'),item('Auto','auto_rickshaw','spawn','auto_rickshaw'),
          item('Rocket','rocket_booster','rocket',null,s.rocket),item('Monster','monster_tyres','monster',null,s.monster)),
        line(item('Sun','sun','weather','sunny',s.weather==='sunny'),
          item('Rain','monsoon','weather','monsoon',s.weather==='monsoon'),
          item('Night','night','weather','night',s.weather==='night')),
        line(item('Garage','garage','garage'),item('Stunt road','pin','stunt')),
        line(...['Low','Medium','High'].map((name,i)=>item(name,null,'quality',i,s.quality===i))))));
};
