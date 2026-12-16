import magicLines1955 from './magic-lines-1955/config.js';
import magicSquares1957 from './magic-squares-1957/config.js';
import flipperBingo1961 from './flipper-bingo-1961/config.js';

export const TABLES = [
  magicLines1955,
  magicSquares1957,
  flipperBingo1961
];

export const DEFAULT_TABLE_ID = 'magic-lines-1955';

export function getTableById(id) {
  return TABLES.find(t => t.id === id) || TABLES[0];
}
