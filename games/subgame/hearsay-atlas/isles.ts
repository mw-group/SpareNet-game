// The twelve isles of the first book, as written in the game's prompt. Rows from north to south; a place is column + row x width.
// p plain, h hill, r river, w wood, s sea. `off` marks who misremembers; the game never tells before it is proven.

import type { Isle } from './rules';

export const ISLES: Isle[] = [
  { land: ['phrhp', 'pwhrh', 'wwwrp', 'hpprw', 'sssss'], spots: { pier: 23, bell: 16, bridge: 18, inn: 17 }, days: 2, folk: [
    { who: 'boatman', says: [['bridge', '1', 'pier'], ['inn', 'e', 'bell']] },
    { who: 'tea', says: [['bell', 'n', 'pier'], ['inn', 'w', 'pier']] },
    { who: 'school', says: [['bell', '2', 'bridge'], ['inn', '1', 'bridge']] },
  ] },
  { land: ['sssss', 'wprhh', 'pprpp', 'wrhhw', 'whrpw'], spots: { pier: 3, ferry: 2, mill: 18, well: 14, light: 9 }, days: 2, folk: [
    { who: 'shepherd', says: [['ferry', '4', 'well'], ['ferry', 'w', 'light']] },
    { who: 'post', says: [['ferry', 'n', 'mill'], ['ferry', '1', 'pier']] },
    { who: 'mender', says: [['well', '1', 'light'], ['light', '3', 'mill']] },
  ] },
  { land: ['ppwws', 'rrrrs', 'wwhhs', 'hphws', 'hppps'], spots: { pier: 19, mill: 20, well: 0, bridge: 5 }, days: 2, folk: [
    { who: 'school', says: [['bridge', 'n', 'pier'], ['mill', 's', 'pier']] },
    { who: 'tea', says: [['well', '1', 'bridge'], ['well', '4', 'mill']] },
    { who: 'boatman', off: true, says: [['well', 'e', 'pier'], ['bridge', 'N', 'mill']] },
  ] },
  { land: ['sppwh', 'swhhw', 'sphpp', 'srrrr', 'swhpw'], spots: { pier: 10, ferry: 18, well: 14, light: 12, statue: 21 }, days: 2, folk: [
    { who: 'mender', says: [['statue', 's', 'pier'], ['light', 'w', 'ferry']] },
    { who: 'shepherd', says: [['statue', '3', 'ferry'], ['light', 'E', 'pier']] },
    { who: 'post', off: true, says: [['ferry', 'w', 'pier'], ['well', '2', 'light']] },
    { who: 'keeper', says: [['ferry', 'w', 'well'], ['light', 'n', 'statue']] },
  ] },
  { land: ['ssssss', 'prhwhh', 'prwwpp', 'wprhwh', 'wrhppw', 'prhppp'], spots: { pier: 1, tea: 15, bridge: 7, orchard: 9, mill: 10 }, days: 2, folk: [
    { who: 'watch', off: true, says: [['mill', '4', 'pier'], ['bridge', '1', 'orchard']] },
    { who: 'tea', says: [['orchard', '3', 'pier'], ['mill', '3', 'bridge']] },
    { who: 'shepherd', says: [['tea', 's', 'pier'], ['tea', '3', 'bridge']] },
    { who: 'school', says: [['mill', '2', 'tea'], ['orchard', '1', 'mill']] },
  ] },
  { land: ['pwrwwp', 'hhrhph', 'ppwrph', 'pphwrp', 'wphprw', 'ssssss'], spots: { pier: 32, ferry: 31, well: 16, mill: 20, bridge: 15, orchard: 12 }, days: 3, folk: [
    { who: 'boatman', off: true, says: [['ferry', '4', 'bridge'], ['bridge', 'E', 'orchard'], ['well', 'e', 'mill']] },
    { who: 'mender', says: [['orchard', '4', 'well'], ['mill', '2', 'pier'], ['mill', 'e', 'orchard']] },
    { who: 'school', says: [['mill', 's', 'bridge'], ['well', 'e', 'ferry'], ['bridge', '1', 'well']] },
    { who: 'post', says: [['bridge', 'n', 'pier'], ['orchard', '4', 'ferry'], ['ferry', 'w', 'mill']] },
  ] },
  { land: ['phwhps', 'whwpws', 'phwpws', 'rrhpps', 'pprrrs', 'phpwhs'], spots: { pier: 5, mill: 1, statue: 7, inn: 9, well: 15, tea: 2 }, days: 2, folk: [
    { who: 'school', says: [['well', '3', 'tea'], ['tea', '3', 'pier'], ['well', '4', 'pier']] },
    { who: 'keeper', says: [['mill', '3', 'inn'], ['statue', '2', 'tea'], ['inn', '3', 'pier']] },
    { who: 'shepherd', says: [['statue', '2', 'inn'], ['mill', '1', 'statue'], ['mill', '4', 'pier']] },
    { who: 'tea', off: true, says: [['inn', '1', 'tea'], ['mill', '1', 'tea'], ['inn', '1', 'well']] },
    { who: 'post', off: true, says: [['well', '3', 'statue'], ['mill', '4', 'well'], ['statue', '1', 'pier']] },
  ] },
  { land: ['hhhwws', 'ppwpws', 'wrpwrs', 'rprrps', 'whhhps', 'pphpps'], spots: { pier: 20, kiln: 12, statue: 26, inn: 28, orchard: 10, well: 22, mill: 2 }, days: 3, folk: [
    { who: 'watch', off: true, says: [['statue', 'E', 'well'], ['kiln', '3', 'pier'], ['orchard', '4', 'pier']] },
    { who: 'boatman', says: [['kiln', 'w', 'well'], ['mill', '3', 'pier'], ['well', 'E', 'pier']] },
    { who: 'mender', says: [['orchard', 'n', 'statue'], ['inn', '3', 'orchard'], ['kiln', 'w', 'statue']] },
    { who: 'tea', says: [['kiln', '4', 'mill'], ['inn', 's', 'mill'], ['statue', '1', 'pier']] },
    { who: 'school', says: [['well', 's', 'orchard'], ['mill', '4', 'statue'], ['well', 'N', 'inn']] },
    { who: 'shepherd', says: [['kiln', 'w', 'inn'], ['orchard', '3', 'mill'], ['orchard', 'n', 'kiln']] },
  ] },
  { land: ['pppprw', 'hphrwh', 'hhprpw', 'wwhprp', 'phwprw', 'ssssss'], spots: { pier: 31, mill: 13, well: 27, inn: 14, bridge: 28, bell: 0, light: 33 }, days: 4, folk: [
    { who: 'mender', says: [['inn', '4', 'bridge'], ['bell', '4', 'inn'], ['mill', 'n', 'light']] },
    { who: 'keeper', off: true, says: [['inn', 'n', 'light'], ['bridge', '3', 'well'], ['mill', 'n', 'bridge']] },
    { who: 'school', says: [['light', 's', 'bridge'], ['mill', '3', 'bell'], ['well', '1', 'light']] },
    { who: 'post', off: true, says: [['well', 's', 'mill'], ['well', '3', 'inn'], ['bridge', '3', 'well']] },
    { who: 'boatman', says: [['bridge', '4', 'pier'], ['inn', '4', 'pier'], ['bell', 'n', 'bridge']] },
    { who: 'watch', says: [['bell', 'w', 'light'], ['mill', 'n', 'pier'], ['inn', 'E', 'mill']] },
  ] },
  { land: ['pppwws', 'rrprrs', 'phrhhs', 'phphws', 'hpwwps', 'whpwps'], spots: { pier: 5, statue: 33, mill: 24, bell: 19, light: 13, inn: 12, orchard: 27 }, days: 4, folk: [
    { who: 'shepherd', says: [['statue', 'w', 'pier'], ['inn', 'N', 'mill'], ['orchard', 'w', 'pier']] },
    { who: 'school', says: [['light', 'N', 'bell'], ['orchard', 's', 'bell'], ['light', 'E', 'inn']] },
    { who: 'watch', says: [['mill', 's', 'pier'], ['orchard', 'e', 'inn'], ['mill', 'w', 'statue']] },
    { who: 'mender', says: [['bell', 'w', 'pier'], ['mill', 's', 'light'], ['inn', 'w', 'statue']] },
    { who: 'tea', says: [['light', 'w', 'pier'], ['orchard', 'E', 'mill'], ['orchard', 'N', 'statue']] },
    { who: 'boatman', off: true, says: [['orchard', 'e', 'light'], ['bell', 'N', 'mill'], ['statue', 'e', 'bell']] },
    { who: 'keeper', says: [['statue', 'e', 'light'], ['inn', 'w', 'bell'], ['inn', 'w', 'pier']] },
  ] },
  { land: ['swpphw', 'shpphh', 'sppwpp', 'swhwpp', 'srrrrr', 'swhhpw'], spots: { pier: 6, bridge: 27, orchard: 14, bell: 4, tea: 35, ferry: 25, well: 34, statue: 31 }, days: 4, folk: [
    { who: 'shepherd', says: [['orchard', '3', 'ferry'], ['orchard', '4', 'bell'], ['orchard', '3', 'pier']] },
    { who: 'post', off: true, says: [['well', 'n', 'orchard'], ['well', 'E', 'statue'], ['bridge', '2', 'well']] },
    { who: 'tea', says: [['tea', 'e', 'orchard'], ['tea', 'E', 'well'], ['tea', '4', 'statue']] },
    { who: 'watch', off: true, says: [['statue', 's', 'orchard'], ['ferry', '1', 'statue'], ['statue', '4', 'pier']] },
    { who: 'boatman', says: [['ferry', 'w', 'tea'], ['ferry', '4', 'well'], ['ferry', '2', 'bridge']] },
    { who: 'school', says: [['bell', 'w', 'tea'], ['bell', 'e', 'ferry'], ['bell', 'n', 'statue']] },
    { who: 'mender', says: [['statue', '3', 'bridge'], ['bridge', 'n', 'tea'], ['bridge', '3', 'orchard']] },
  ] },
  { land: ['hwprhh', 'whrpww', 'phwrwh', 'ppprpp', 'pwprhp', 'ssssss'], spots: { pier: 32, mill: 0, well: 18, ferry: 33, tea: 26, bridge: 21, orchard: 9, light: 7 }, days: 3, folk: [
    { who: 'keeper', says: [['ferry', 'e', 'light'], ['bridge', 'n', 'tea'], ['mill', '3', 'well']] },
    { who: 'tea', says: [['ferry', '2', 'bridge'], ['light', 'w', 'bridge'], ['well', '3', 'bridge']] },
    { who: 'school', says: [['ferry', 'e', 'pier'], ['mill', 'n', 'ferry'], ['tea', 'e', 'well']] },
    { who: 'boatman', off: true, says: [['tea', 's', 'mill'], ['orchard', 'E', 'light'], ['well', 'N', 'ferry']] },
    { who: 'shepherd', off: true, says: [['mill', '1', 'bridge'], ['ferry', '2', 'tea'], ['well', 'n', 'pier']] },
    { who: 'mender', says: [['light', 'e', 'well'], ['mill', '2', 'light'], ['orchard', 'N', 'ferry']] },
    { who: 'master', off: true, says: [['well', 'w', 'orchard'], ['orchard', '4', 'tea'], ['tea', 'e', 'pier']] },
    { who: 'post', says: [['light', '4', 'tea'], ['orchard', '4', 'mill'], ['bridge', '2', 'orchard']] },
  ] },
];
