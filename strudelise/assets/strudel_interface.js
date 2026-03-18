(function() {
  const script = document.createElement('script');
  script.src = 'https://unpkg.com/@strudel/web@latest';
  script.onload = async () => {
    const ds = 'https://raw.githubusercontent.com/felixroos/dough-samples/main/';

    await initStrudel({
      prebake: () => Promise.all([
        samples(ds + 'piano.json'),               // Piano sounds
        samples(ds + 'EmuSP12.json'),               // Drum sounds
      ])
    });

    // Save hush and evaluate for the loaded strudel component
    // Known bug where browser creates multiple instances otherwise
    const _hush = hush;
    const _evaluate = evaluate;

    
    window.strudelPlay = (strudel_pattern) => {
      _evaluate(strudel_pattern);
    };
    
    window.strudelStop = () => {
      _hush();
    };
    
    window.strudelReady = true;
  };
  document.head.appendChild(script);
})();

window.dash_clientside = window.dash_clientside || {};
window.dash_clientside.strudel = {
  play: function(n_clicks, strudel_pattern) {
    window.strudelPlay(strudel_pattern);
  },

  stop: function(n_clicks) {
    window.strudelStop();
  }
};
