// Every hero's portrait and clothes. The first look of each list is the hero's own, the others are models with other clothes.
const portraits = {
  Tiger:require('../../assets/Tiger.webp'), Tigress:require('../../assets/Tigress.webp'),
  Bear:require('../../assets/Bear.webp'), SheBear:require('../../assets/SheBear.webp'),
  Stag:require('../../assets/Stag.webp'), Doe:require('../../assets/Doe.webp'),
};
const clothes = {Tiger:[['Jacket','Tiger'],['Kurta','TigerKurta']], Tigress:[['Coat','Tigress'],['Zip jacket','TigressJacket']]};
for (const name of ['Fox','Goat','Langur','Buffalo']) {
  clothes[name] = [['Original',name],['Look 2',name+'_1'],['Look 3',name+'_2']];
}
const wearer = look => Object.keys(clothes).find(name => clothes[name].some(([, model]) => model === look)) || look;
module.exports = {portraits, clothes, wearer};
