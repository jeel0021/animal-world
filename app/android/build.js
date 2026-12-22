// Stage npm, Metro and Gradle output outside the Godot and source trees.
const fs = require('node:fs');
const path = require('node:path');
const {execFileSync} = require('node:child_process');
const crypto = require('node:crypto');
const app = path.resolve(__dirname, '..');
const root = path.dirname(app);
const stage = path.join(root, 'build/hybrid');
const env = {...process.env, JUNGLE_ROOT: root};
execFileSync('sh', [path.join(root, 'scripts/tools/disk_check.sh')], {stdio:'inherit'});
fs.mkdirSync(stage, {recursive: true});
fs.rmSync(path.join(stage, 'android/app/src'), {recursive:true, force:true});
for (const name of ['android', 'src', 'assets', 'App.js', 'index.js', 'package.json',
  'babel.config.js', 'metro.config.js']) {
  const target = path.join(stage, name);
  if (['src', 'assets'].includes(name)) fs.rmSync(target, {recursive:true, force:true});
  fs.cpSync(path.join(app, name), target, {recursive: true});
}
const res = path.join(stage, 'android/app/src/main/res/drawable-nodpi');
fs.mkdirSync(res, {recursive:true});
for (const [dest, src] of Object.entries({icon:'app_icon', foreground:'adaptive_foreground', background:'adaptive_background'})) {
  fs.copyFileSync(path.join(root, 'assets/ui_branding/textures', src+'.webp'), path.join(res, 'jungle_'+dest+'.webp'));
}
function run(command, args, cwd) {
  execFileSync(command, args, {cwd, env, stdio:'inherit'});
}
run('npm', ['install','--prefer-offline','--legacy-peer-deps','--ignore-scripts','--no-audit','--no-fund'], stage);
// The CLI may bring optional declaration packages. They are unused by Metro.
fs.rmSync(path.join(stage, 'node_modules/@types'), {recursive:true, force:true});
const wrapper = path.join(stage, 'node_modules/@react-native/gradle-plugin/gradlew');
const abis = env.JUNGLE_ABIS || 'arm64-v8a,armeabi-v7a';
run('sh', [wrapper, '--no-daemon', '-PreactNativeArchitectures='+abis, ':app:exportJungleCityApk'], path.join(stage, 'android'));
const apk = path.join(root, 'build/JungleCity.apk');
const bytes = fs.readFileSync(apk);
const digest = crypto.createHash('sha256').update(bytes).digest('hex');
fs.writeFileSync(apk+'.sha256', digest+'  JungleCity.apk\n');
console.log(apk, bytes.length, digest);
