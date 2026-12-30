const React = require('react');
const {View, ScrollView} = require('react-native');
const {h, useTight, fill, color, row, label, round, pill} = require('./theme');
const {entry, settings} = require('./list');
const {command} = require('../bridge');

const vehicle = (text, glyph, value) => entry({text, glyph, onPress:() => command('spawn', value)});
const weather = (s, text, glyph, value) => entry({text, glyph, chosen:s.weather === value, onPress:() => command('weather', value)});
/** What each group of the phone holds. */
const GROUPS = {
  Vehicles: s => [
    vehicle('Bike', 'bike', 'motorcycle'), vehicle('Auto', 'auto', 'auto_rickshaw'), vehicle('Car', 'car', 'hatchback'),
    vehicle('Jeep', 'jeep', 'jeep'), vehicle('Police', 'police', 'police_car'),
    entry({text:'Rocket', glyph:'boost', chosen:s.rocket, onPress:() => command('rocket')}),
    entry({text:'Monster', glyph:'wheel', chosen:s.monster, onPress:() => command('monster')}),
  ],
  World: s => [
    entry({text:'Start', glyph:'home', onPress:() => command('garage')}),
    entry({text:'Stunt park', glyph:'ramp', onPress:() => command('stunt')}),
    weather(s, 'Auto', 'sun', 'auto'), weather(s, 'Sun', 'sun', 'sunny'), weather(s, 'Rain', 'rain', 'monsoon'), weather(s, 'Night', 'night', 'night'),
    entry({text:'Practice', glyph:'practice', onPress:() => command('practice')}),
    entry({text:'Wave', glyph:'wave', onPress:() => command('wave')}),
  ],
  Settings: settings,
};
const glyphs = {Vehicles:'car', World:'sun', Settings:'settings'};

/** Two narrow columns on the dark left side: what to open, and what is in it. The game stays in view. */
module.exports = function Phone({state:s}) {
  const [missions, show] = React.useState(false);
  const [group, open] = React.useState('Vehicles');
  const tight = useTight();
  if (missions) return h(View, {style:{width:'70%', maxWidth:560, height:'100%', gap:10}},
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
          {accessibilityLabel:(s.jobs.retry === j.id ? 'Retry ' : 'Start ') + j.title})))));
  return h(View, {style:{...fill, flexDirection:'row', gap:tight ? 10 : 18}},
    h(View, {style:{width:150}},
      h(View, {style:{...row, height:tight ? 40 : 52}}, round('Close', 'close', () => command('screen', 'play'), 'small'),
        label('Phone', {fontSize:18})),
      h(ScrollView, null,
        ...Object.keys(GROUPS).map(text => entry({text, glyph:glyphs[text], chosen:group === text, onPress:() => open(text)})),
        h(View, {key:'line', style:{height:1, marginVertical:4, marginLeft:13, backgroundColor:color.line}}),
        entry({text:'Missions', glyph:'missions', onPress:() => show(true)}),
        entry({text:'Map', glyph:'map', onPress:() => command('screen', 'map')}),
        entry({text:'Hero', glyph:'hero', onPress:() => command('screen', 'creator')}))),
    h(View, {style:{width:1, backgroundColor:color.line}}),
    h(ScrollView, {key:group, style:{flexGrow:0, width:190}, contentContainerStyle:{paddingTop:tight ? 0 : 8}}, ...GROUPS[group](s)));
};
