// Optional equipment toggles shown under "My car" for the 1995 GMC Sonoma Extended Cab.
export default {
  ac: {
    name: 'A/C',
    button: ['Show working A/C', 'Show A/C as it is'],
    now: 'As it is (off its bracket, no belt)',
    options: { working: 'Complete and working' },
  },
  swayRear: { name: 'Rear sway bar', now: 'None (factory)', options: { blazer: 'Blazer bar on ZQ8-style brackets (mockup)' } },
  canopy: {
    name: 'Bed canopy',
    now: 'LEER canopy',
    options: { open: 'Open bed' },
    takesOff: { open: ['leerCanopy'] },
  },
  dashSpeakers: { name: 'Dash corner speakers', now: 'None', options: { added: 'Added, wired with the doors' } },
};
