import galacticRamp1982 from './galactic-ramp-1982/config.js';
import royalTiger1977 from './royal-tiger-1977/config.js';
import silverComet1974 from './silver-comet-1974/config.js';
import magicLines1955 from './magic-lines-1955/config.js';
import magicSquares1957 from './magic-squares-1957/config.js';
import flipperBingo1961 from './flipper-bingo-1961/config.js';
import flipperSquares1962 from './flipper-squares-1962/config.js';

export const TABLES = [
  magicLines1955,
  magicSquares1957,
  flipperBingo1961,
  flipperSquares1962,
  silverComet1974,
  royalTiger1977,
  galacticRamp1982
];

export const DEFAULT_TABLE_ID = 'magic-lines-1955';

export function getTableById(id) {
  return TABLES.find(t => t.id === id) || TABLES[0];
}
