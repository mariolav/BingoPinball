import magicLines1955 from './magic-lines-1955/config.js';

export const TABLES = [
  magicLines1955
];

export const DEFAULT_TABLE_ID = 'magic-lines-1955';

export function getTableById(id) {
  return TABLES.find(t => t.id === id) || TABLES[0];
}
