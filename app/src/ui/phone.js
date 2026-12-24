const React = require("react");
const {View, ScrollView} = require('react-native');
const {h, fill, color, row, label, round, pill} = require('./theme');
const {command, report} = require('../bridge');

module.exports = function Phone({state:s}) {
  const [missions, show] = React.useState(false);
  if (missions) return h(View, {style:{...fill, alignItems:'center', justifyContent:'center'}},
    h(View, {style:{width:'93%', maxWidth:600, maxHeight:'100%', backgroundColor:color.solid, borderRadius:28, padding:14, gap:10}},
      h(View, {style:row}, round('Back to phone', 'back', () => show(false), 'small'),
        label(s.jobs.role || 'Missions', {flex:1, fontSize:18}),
        label(s.jobs.points + ' points', {fontSize:13, color:color.dim}),
        s.mission && pill('End mission', null, () => command('mission_end')),
        round('Close', 'close', () => command('screen','play'), 'small')),
      h(ScrollView, {contentContainerStyle:{gap:10}}, ...s.jobs.list.map(j =>
        h(View, {key:j.id, style:row},
          h(View, {style:{flex:1, gap:3, paddingLeft:8}},
            label(j.title + '  ·  ' + j.points + ' points'),
            label(j.story, {fontSize:12}),
            label(j.place + '  ·  ' + (j.done ? 'Done' : s.mission?.id === j.id ? 'Active' : 'Open') + (j.best ? ' · Best ' + j.best.toFixed(2) + ' s' : ''), {fontSize:11, color:color.dim})),
          !j.done && !s.mission && pill(s.jobs.retry === j.id ? 'Retry' : 'Start', 'play', () => command('mission', j.id),
            {accessibilityLabel:(s.jobs.retry === j.id ? 'Retry ' : 'Start ') + j.title}))))));
  const item = (name, glyph, action, value, active) =>
    pill(name, glyph, () => command(action, value), {wide:true, active});
  const line = (...items) => h(View, {style:row}, ...items);
  return h(View, {style:{...fill, alignItems:'center', justifyContent:'center'}},
    h(View, {style:{backgroundColor:color.solid, borderWidth:1, borderColor:color.line, borderRadius:28, padding:14,
        width:'93%', maxWidth:600, maxHeight:'100%', gap:10}},
      line(label('Phone', {flex:1, fontSize:18, marginLeft:8}),
        pill('Missions', null, () => show(true)),
        pill('Map', 'map', () => command('screen', 'map')),
        pill('Hero', 'hero', () => command('screen', 'creator')),
        round('Close', 'close', () => command('screen', 'play'), 'small')),
      h(ScrollView, {contentContainerStyle:{gap:8}},
        line(item('Bike', 'bike', 'spawn', 'motorcycle'), item('Auto', 'auto', 'spawn', 'auto_rickshaw'),
          item('Car', 'car', 'spawn', 'hatchback'), item('Jeep', 'jeep', 'spawn', 'jeep'), item('Police', 'police', 'spawn', 'police_car')),
        line(item('Rocket', 'boost', 'rocket', null, s.rocket), item('Monster', 'wheel', 'monster', null, s.monster),
          item('Start', 'home', 'garage'), item('Stunt park', 'ramp', 'stunt')),
        line(item('Sun', 'sun', 'weather', 'sunny', s.weather === 'sunny'),
          item('Rain', 'rain', 'weather', 'monsoon', s.weather === 'monsoon'),
          item('Night', 'night', 'weather', 'night', s.weather === 'night'),
          item('Practice', 'practice', 'practice'), item('Wave', 'wave', 'wave')),
        line(...['Low', 'Medium', 'High'].map((name, i) => item(name, null, 'quality', i, s.quality === i)),
          item('Music', null, 'music', !s.music, s.music), item('Sound', null, 'sound', !s.sound, s.sound),
          pill('Report', null, report, {wide:true})))));
};
