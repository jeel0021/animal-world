const {View, Image, ActivityIndicator} = require('react-native');
const {h, fill, color} = require('./theme');
module.exports = function Splash() {
  return h(View, {style:{...fill, backgroundColor:color.solid}},
    h(Image, {source:require('../../assets/splash.webp'), style:{width:'100%',height:'100%'},resizeMode:'cover'}),
    h(Image, {source:require('../../assets/title.webp'), resizeMode:'contain',
      style:{position:'absolute',top:'9%',left:'4%',width:'40%',height:'42%'}}),
    h(ActivityIndicator, {color:color.marigold, size:'large',style:{position:'absolute',bottom:'9%',left:'22%'}}));
};
