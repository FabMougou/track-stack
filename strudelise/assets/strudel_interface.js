// [REFERENCE 10]
(function() {
  const script = document.createElement('script');
  script.src = 'https://unpkg.com/@strudel/web@latest';
  script.onload = async () => {
    const dough_samples = 'https://raw.githubusercontent.com/felixroos/dough-samples/main/';

    await initStrudel({
      prebake: () => Promise.all([
        samples(dough_samples + 'piano.json'), // Piano sounds
        samples(dough_samples + 'EmuSP12.json'),// Drum sounds
        // No need for bass sound 'sine', comes with Strudel web package
      ])
    });

    // Save hush and evaluate for the loaded strudel component
    // Bug where browser creates multiple instances otherwise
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
