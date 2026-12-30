const React = require('react');
const {AppState} = require('react-native');
const {subscribe, watchCommands, setSprint} = require('./bridge');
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
  const [roles, setRoles] = React.useState({});
  const [notice, setNotice] = React.useState('');
  const pending = React.useRef(new Map());
  React.useEffect(() => {
    let timer;
    const stopCommands = watchCommands((action, value, seq) => {
      let patch;
      if (action === 'screen') patch = {screen:value};
      else if (action === 'creator_back') {
        setState(previous => {
          const screen = previous.setup ? 'menu' : 'play';
          pending.current.set('screen', {seq, value:screen});
          return {...previous, screen};
        });
        return;
      }
      else if (action === 'apply' || action === 'mission') patch = {screen:'play'};
      else if (action === 'new') patch = {screen:'creator'};
      else if (action === 'continue') patch = {screen:'play'};
      else if (action === 'go') patch = {screen:'play'};
      else if (action === 'weather') patch = {weather:value};
      else if (action === 'quality' || action === 'music' || action === 'sound') patch = {[action]:value};
      else if (action === 'rocket' || action === 'monster' || action === 'telescope' || action === 'view') {
        const key = {telescope:'looking', view:'first'}[action] || action;
        setState(previous => {
          const next = !previous[key];
          pending.current.set(key, {seq, value:next});
          return {...previous, [key]:next};
        });
        return;
      }
      if (patch) {
        for (const [key, next] of Object.entries(patch)) pending.current.set(key, {seq, value:next});
        setState(previous => ({...previous, ...patch}));
      }
    });
    const unsubscribe = subscribe({
      jobs: setJobs, skins: setSkins, roles: setRoles, state: patch => setState(previous => {
        const ack = patch.command_seq || 0;
        const next = {...previous, ...patch};
        for (const [key, wanted] of pending.current) {
          if (ack >= wanted.seq) pending.current.delete(key);
          else next[key] = wanted.value;
        }
        return next;
      }), insets: setInsets,
      notice: ({message, duration}) => {
        clearTimeout(timer);
        setNotice(message);
        timer = setTimeout(() => setNotice(''), duration * 1000);
      },
    });
    const inactive = AppState.addEventListener('change', mode => {
      if (mode !== 'active') clear();
    });
    return () => { clearTimeout(timer); inactive.remove(); unsubscribe(); stopCommands(); clear(); };
  }, []);
  React.useEffect(() => {
    clear();
  }, [state.screen, state.driving, state.hero]);
  const say = (message, seconds) => {
    setNotice(message);
    setTimeout(() => setNotice(''), seconds * 1000);
  };
  return {state:{...state, jobs, skins, roles}, insets, notice, say};
}
module.exports = useGame;
