const React = require('react');
const {AppState, BackHandler} = require('react-native');
const {command, subscribe, setSprint} = require('./bridge');
const {liftAll} = require('./touch');

function clear() {
  liftAll();
  setSprint(false);
}

function useGame() {
  const [state, setState] = React.useState({screen:'splash'});
  const [insets, setInsets] = React.useState([0,0,0,0]);
  const [jobs, setJobs] = React.useState({points:0, list:[]});
  const [skins, setSkins] = React.useState({});   // the costumes each hero can wear today
  const [notice, setNotice] = React.useState('');
  React.useEffect(() => {
    let timer;
    const unsubscribe = subscribe({
      jobs: setJobs, skins: setSkins, state: patch => setState(previous => ({...previous, ...patch})), insets: setInsets,
      notice: ({message, duration}) => {
        clearTimeout(timer);
        setNotice(message);
        timer = setTimeout(() => setNotice(''), duration * 1000);
      },
    });
    const inactive = AppState.addEventListener('change', mode => {
      if (mode !== 'active') clear();
    });
    return () => { clearTimeout(timer); inactive.remove(); unsubscribe(); clear(); };
  }, []);
  React.useEffect(() => {
    clear();
    if (global.gc) global.gc();   // the last screen's views stay in memory until this runs, and by itself it hardly ever does
    const back = BackHandler.addEventListener('hardwareBackPress', () => {
      if (state.screen !== 'splash') command('screen', state.screen === 'play' ? 'pause' : 'play');
      return true;
    });
    return () => back.remove();
  }, [state.screen, state.driving, state.hero]);
  return {state:{...state, jobs, skins}, insets, notice};
}
module.exports = useGame;
