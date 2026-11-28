window.CASE = (T) => ({
  C: { ink: '#1B2A1F', ink2: '#2E4734', paper: '#F0EDDF', cream: '#FBF8EC', hi: '#F0A32F', hi2: '#5E9BD1', red: '#E1442F', shadow: '#E1442F', dot: '#5E9BD1', wood: '#8E6236', stone: '#A7AC9E' },
  caseNo: 'CASE No.1908-TG', year: '1908', title: ['THE TUNGUSKA', 'EVENT'],
  hook: g => { const b = el('g', { transform: 'translate(0 -90) scale(0.7)' }, g); P.burst(b); P.trees(el('g', { transform: 'translate(0 120) scale(0.8)' }, g)); },
  exhibits: [
    { head: ['2,000 KM²', 'FLATTENED'], draw: g => P.trees(g), stamp: '80M TREES', stampAt: 2.4, sy: 1370 },
    { head: ['NIGHTS', 'GLOWED'], draw: g => { el('circle', { r: 220, fill: C.hi, opacity: .35 }, g); P.book(el('g', { transform: 'scale(0.7)' }, g)); }, stamp: 'READ AT NIGHT', stampAt: 2.6, sy: 1380 },
    { head: ['NO', 'CRATER'], dark: true, draw: g => P.nocrater(g), stamp: 'NOTHING', stampAt: 1.6, sy: 1350 },
  ],
  options: ['METEOR AIRBURST', 'A COMET', 'SOMETHING ELSE'], optT: [0.5, 2.0, 2.7],
});
