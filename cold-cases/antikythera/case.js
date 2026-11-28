window.CASE = (T) => ({
  C: { ink: '#123238', ink2: '#1E4C54', paper: '#EFEBDD', cream: '#FBF7EA', hi: '#D9A441', hi2: '#3F8FB5', red: '#E0533A', shadow: '#E0533A', dot: '#3F8FB5', wood: '#9A6B3F', stone: '#9FB0AE' },
  caseNo: 'CASE No.0100BC-AM', year: '100 BC', title: ['ANTIKYTHERA', 'MECHANISM'], titleSize: 84,
  hook: g => { P.gear(g, -60, -40, 120, 18); P.gear(g, 120, 90, 70, 12, '#3F8FB5'); P.gear(g, -120, 140, 50, 10); },
  exhibits: [
    { head: ['30 BRONZE', 'GEARS'], draw: g => { P.gear(g, -80, -60, 140, 20); P.gear(g, 140, 90, 80, 13, '#3F8FB5'); P.gear(g, -150, 160, 60, 10); }, stamp: 'SHOEBOX SIZE', stampAt: 2.4, sy: 1390 },
    { head: ['SUN, MOON,', 'ECLIPSES'], draw: g => P.dial(g) },
    { head: ['1,000 YEARS', 'AHEAD'], dark: true, draw: g => { P.gear(g, 0, 0, 160, 22); }, stamp: 'NO EQUAL', stampAt: 2.0, sx: 560, sy: 1380 },
  ],
  options: ['ARCHIMEDES', 'HIPPARCHUS', 'UNKNOWN GENIUS'], optT: [0.5, 1.4, 2.4],
});
