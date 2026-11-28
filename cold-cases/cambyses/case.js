window.CASE = (T) => ({
  C: { ink: '#3A2412', ink2: '#5A3A1E', paper: '#F4E7CC', cream: '#FFF5E0', hi: '#E8B04A', hi2: '#2F7F9E', red: '#D8432C', shadow: '#2F7F9E', dot: '#2F7F9E', wood: '#B07A40', stone: '#B7AE9C' },
  caseNo: 'CASE No.0525BC-LA', year: '525 BC', title: ['THE LOST', 'ARMY'],
  hook: g => { P.dune(g); const s = el('g', { transform: 'translate(0 -40) scale(0.6)' }, g); P.spears(s, 5); },
  exhibits: [
    { head: ['50,000', 'SOLDIERS'], draw: g => P.spears(g, 7), stamp: 'TO SIWA', stampAt: 2.6, sx: 600, sy: 1380 },
    { head: ['BURIED BY', 'SAND?'], draw: g => { P.storm(g); P.dune(el('g', { transform: 'translate(0 120)' }, g)); } },
    { head: ['NO TRACE', 'FOUND'], dark: true, draw: g => P.dune(g), stamp: 'NOTHING', stampAt: 1.6, sy: 1350 },
  ],
  options: ['A SANDSTORM', 'A BATTLE', 'NEVER HAPPENED'], optT: [0.6, 1.4, 2.2],
});
