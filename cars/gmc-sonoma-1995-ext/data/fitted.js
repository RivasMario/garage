// Optional equipment toggles shown under "My car" for the 1995 GMC Sonoma Extended Cab.
export default {
  ac: {
    name: 'A/C',
    button: ['Show working A/C', 'Show A/C as it is'],
    now: 'As it is (off its bracket, no belt)',
    options: { working: 'Complete and working' },
  },
  swayRear: { name: 'Rear sway bar', now: 'None (factory)', options: { blazer: 'Blazer bar on ZQ8-style brackets (mockup)' } },
  lmcRide: { name: 'Shocks, brake hoses and arm bushings', now: 'Factory type', options: { kit: 'LMC: KYB shocks, braided hoses, polyurethane bushings' } },
  lmcExhaust: { name: 'Exhaust', now: 'Factory type', options: { kit: 'LMC: 3 in cat-back' } },
  lmcCabin: { name: 'Cab trim', now: 'As it is', options: { kit: 'LMC: carpet, dash and bezel covers, handles, seals' } },
  canopy: {
    name: 'Bed canopy',
    now: 'LEER canopy',
    options: { open: 'Open bed' },
    takesOff: { open: ['leerCanopy'] },
  },
  dashSpeakers: { name: 'Dash corner speakers', now: 'None', options: { added: 'Added, wired with the doors' } },
};
