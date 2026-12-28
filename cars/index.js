// The cars in the garage. The first one shows until the user picks another. `at`: the folder with its data/ and model/.
// To add one: node scripts/new-car.mjs, which also writes its line here. Guide: car-src/README.md
export default [
  { id: 'mx5-mazdaspeed-2005', name: '2005 Mazda MX-5 Mazdaspeed', at: '', saved: '' }, // was here before there were others, so what people saved for it has no prefix
  { id: 'gmc-sonoma-1995-ext', name: '1995 GMC Sonoma Extended Cab', at: 'cars/gmc-sonoma-1995-ext/' },
  { id: 'gmc-sonoma-1995-reg', name: '1995 GMC Sonoma Regular Cab', at: 'cars/gmc-sonoma-1995-reg/' },
  { id: 'toyota-yaris-2015', name: '2015 Toyota Yaris L 5-Door', at: 'cars/toyota-yaris-2015/' },
];
