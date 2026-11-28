window.CASE = (T) => ({
  C: { ink: '#2A1F3D', ink2: '#433366', paper: '#F3EBDA', cream: '#FFF6E6', hi: '#F2B33D', hi2: '#3FA37A', red: '#E2445C', shadow: '#E2445C', dot: '#3FA37A', wood: '#B5834F', stone: '#A9A2B5' },
  caseNo: 'CASE No.1400-VM', year: '1400s', title: ['THE VOYNICH', 'MANUSCRIPT'],
  hook: g => { const s = el('g', { transform: 'translate(0 20) scale(0.95)' }, g); P.book(s); },
  exhibits: [
    { head: ['CARBON-', 'DATED'], draw: g => { el('rect', { x: -250, y: -110, width: 500, height: 220, rx: 14, fill: C.cream, ...ink() }, g); txt(g, '1404–1438', { x: 0, y: 30, 'font-size': 96, 'font-family': F.bagel, fill: C.ink, 'text-anchor': 'middle' }); }, stamp: 'EARLY 1400s', stampAt: 2.2, sy: 1350 },
    { head: ['UNKNOWN', 'ALPHABET'], draw: g => P.glyphs(g), stamp: 'UNREADABLE', stampAt: 1.8, sy: 1380 },
    { head: ['PLANTS', 'THAT DON\'T', 'EXIST'], dark: true, hsize: 90, draw: g => { const s = el('g', { transform: 'scale(2.2) translate(-110 -40)' }, g); el('path', { d: 'M110 60 q-30 -60 0 -110 q30 50 0 110 M110 60 L110 120 M110 90 q-40 -10 -50 -40 M110 90 q40 -10 50 -40', fill: C.hi2, ...ink({ 'stroke-width': 4 }) }, s); }, py: 1120 },
  ],
  options: ['A HOAX', 'LOST LANGUAGE', 'SECRET CODE'], optT: [0.5, 1.2, 2.2],
});
