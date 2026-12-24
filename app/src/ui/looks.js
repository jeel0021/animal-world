// Every hero's portrait and clothes. The first look of each list is the hero's own, the others are models with other clothes.
const portraits = {
  Tiger:require('../../assets/Tiger.webp'), Tigress:require('../../assets/Tigress.webp'),
  Bear:require('../../assets/Bear.webp'), SheBear:require('../../assets/SheBear.webp'),
  Stag:require('../../assets/Stag.webp'), Doe:require('../../assets/Doe.webp'),
  Buffalo:require('../../assets/Buffalo.webp'),
  Fox:require('../../assets/Fox.webp'),
  Goat:require('../../assets/Goat.webp'),
  Langur:require('../../assets/Langur.webp'),
  Lion:require('../../assets/Lion.webp'),
  Lioness:require('../../assets/Lioness.webp'),
  Wolf:require('../../assets/Wolf.webp'),
  Rhino:require('../../assets/Rhino.webp'),
  Peahen:require('../../assets/Peahen.webp'),
  Macaque:require('../../assets/Macaque.webp'),
  Nilgai:require('../../assets/Nilgai.webp'),
  BuffaloCow:require('../../assets/BuffaloCow.webp'),
  SheGoat:require('../../assets/SheGoat.webp'),
  LangurNurse:require('../../assets/LangurNurse.webp'),
  SheWolf:require('../../assets/SheWolf.webp'),
  Eagle:require('../../assets/Eagle.webp'),
  Parrot:require('../../assets/Parrot.webp'),
  Peacock:require('../../assets/Peacock.webp'),
};
const women = ['Tigress','SheBear','Doe','Lioness','Peahen','Fox','BuffaloCow','SheGoat','LangurNurse','SheWolf','Parrot'];
const clothes = {Tiger:[['Jacket','Tiger'],['Kurta','TigerKurta']], Tigress:[['Coat','Tigress'],['Zip jacket','TigressJacket']]};
for (const name of ['Fox','Goat','Langur','Buffalo']) {
  clothes[name] = [['Original',name],['Look 2',name+'_1'],['Look 3',name+'_2']];
}
const wearer = look => Object.keys(clothes).find(name => clothes[name].some(([, model]) => model === look)) || look;
module.exports = {women, portraits, clothes, wearer};
