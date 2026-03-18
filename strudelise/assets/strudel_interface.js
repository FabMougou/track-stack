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

    window.strudelReady = true;
    
    const attachListener = setInterval(() => {
      const playbackBtn = document.getElementById('playback-btn');
      if (!playbackBtn) return;
      clearInterval(attachListener);
      
      playbackBtn.addEventListener('click', () => {
        console.log("clicked", window.strudelIsPlaying);



        if (window.strudelIsPlaying) {        // playing => not playing
          console.log("ENTERED STOPPING SELECTION")
          hush();
          window.strudelIsPlaying = false;
          playbackBtn.textContent = '▶';
        } else {                              // not playing => playing
          const pattern = window.strudelPattern;
          if (!pattern) return;
          hush();
          evaluate(pattern);
          window.strudelIsPlaying = true;
          playbackBtn.textContent = '⏹';
        }
      });
    }, 1000);
  };
  document.head.appendChild(script);
})();

// window.dash_clientside = window.dash_clientside || {};
// window.dash_clientside.strudel = {
//   set_pattern: function(strudel_pattern) {
//     window.strudelPattern = strudel_pattern;
//     return window.dash_clientside.no_update;
//   }
// }



window.dash_clientside = window.dash_clientside || {};
window.dash_clientside.strudel = {
  // Called whenever the pattern changes (e.g. from a dropdown/input)
  set_pattern: function(strudel_pattern) {
    window.strudelPattern = strudel_pattern;
    return window.dash_clientside.no_update;
  }
};

// (function() {
//   const script = document.createElement('script');
//   script.src = 'https://unpkg.com/@strudel/web@1.0.3';
//   script.onload = async () => {
//     await initStrudel({
//       prebake: () => Promise.all([
//         samples('https://raw.githubusercontent.com/felixroos/dough-samples/main/tidal-drum-machines.json'),
//         samples('https://raw.githubusercontent.com/felixroos/dough-samples/main/piano.json'),
//         samples('https://raw.githubusercontent.com/felixroos/dough-samples/main/vcsl.json'),
//       ])
//     });
//     window.strudelReady = true;
//     console.log('Strudel ready');

//     // Wait for Dash to render the button, then attach directly
//     const attachListener = setInterval(() => {
//       const btn = document.getElementById('playback-btn');
//       if (!btn) return;
//       clearInterval(attachListener);

//       btn.addEventListener('click', () => {
//         console.log("ran!")
//         if (window.strudelIsPlaying) {
//           hush();
//           window.strudelIsPlaying = false;
//           btn.textContent = '▶';
//         } else {
//           const pattern = window.strudelPattern;
//           if (!pattern) return;
//           hush();
//           evaluate(pattern);
//           window.strudelIsPlaying = true;
//           btn.textContent = '⏹';
//         }
//       });
//     }, 1000);
//   };
//   document.head.appendChild(script);
// })();

// window.dash_clientside = window.dash_clientside || {};
// window.dash_clientside.strudel = {
//   // Called whenever the pattern changes (e.g. from a dropdown/input)
//   set_pattern: function(strudel_pattern) {
//     window.strudelPattern = strudel_pattern;
//     return window.dash_clientside.no_update;
//   }
// };