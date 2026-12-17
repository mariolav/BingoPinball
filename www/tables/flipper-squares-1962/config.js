import flipperBingo1961 from '../flipper-bingo-1961/config.js';

export default {
  id: 'flipper-squares-1962',
  name: 'FLIPPER SQUARES',
  manufacturer: 'BALLY 1962',
  artStyle: 'vegas',
  description: 'Working Left & Right mechanical flippers paired with 4 clockwise-rotating corner squares (A, B, C, D) around fixed #16!',

  theme: {
    glassBg: 'linear-gradient(180deg, #3b124d 0%, #5a1b6e 38%, #3f1352 72%, #22092e 100%)',
    marqueeBg: 'linear-gradient(180deg, #b81f48 0%, #821230 55%, #52091d 100%)'
  },

  assets: {
    backglassImage: null,
    playfieldImage: null
  },

  payouts: { 3: 4, 4: 16, 5: 75 },
  oddsSteps: [1, 2, 3, 4, 5, 6, 7, 8],

  features: {
    magicLines: false,
    magicSquares: true,
    fixedCenterNum: 16,
    flippers: true,
    starSpots: [25, 10],
    extraBallsMax: 3
  },

  // Reuses the proven 1961 Flipper Bingo playfield geometry, flippers & outhole
  geometry: {
    ...flipperBingo1961.geometry,
    apronCards: [
      {
        id: 'magic', x: 28, y: 698, w: 122, h: 58,
        title: 'FLIPPER SQUARES • 1962',
        lines: ['USE L & R FLIPPERS TO', 'AIM FOR 1-25 HOLES &', 'ROTATE SQUARES A-D', 'AROUND FIXED #16!'],
        cta: 'CLICK CARD FOR RULES', accent: '#6d1b85'
      },
      {
        id: 'stars', x: 278, y: 698, w: 122, h: 58,
        title: 'STAR SPOTS & OUTHOLE',
        lines: ['ROLL OVER LIT ★ STAR', 'TO SPOT #25 OR #10.', 'DON\'T DRAIN BETWEEN', 'THE FLIPPERS!'],
        cta: 'CLICK CARD FOR RULES', accent: '#9e1938'
      }
    ]
  }
};
