import magicLines1955 from '../magic-lines-1955/config.js';

export default {
  id: 'magic-squares-1957',
  name: 'MAGIC SQUARES',
  manufacturer: 'BALLY 1957',
  artStyle: 'starlight',
  description: 'Classic 5-ball 1-25 Bingo with 4 clockwise-rotating corner 2x2 squares, fixed center cross, and #16 always dead center.',

  theme: {
    glassBg: 'linear-gradient(180deg, #1b285c 0%, #263c7a 36%, #1f2e63 68%, #131c40 100%)',
    marqueeBg: 'linear-gradient(180deg, #a81c3a 0%, #781028 55%, #4d0818 100%)'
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
    starSpots: [25, 10],
    extraBallsMax: 3
  },

  // Reuse the exact same proven 25-hole playfield layout, posts, stars, and walls
  geometry: {
    ...magicLines1955.geometry,
    apronCards: [
      {
        id: 'magic', x: 28, y: 698, w: 122, h: 58,
        title: '5 BALLS • MAGIC SQUARES',
        lines: ['BET BEFORE BALL 1', 'TO RAISE ODDS & LIGHT', 'MAGIC SQUARES.', 'ROTATE 4 CORNERS', 'AROUND FIXED #16.'],
        cta: 'CLICK CARD FOR RULES', accent: '#9e1938'
      },
      {
        id: 'stars', x: 278, y: 698, w: 122, h: 58,
        title: 'STAR SPOTS & RETURN',
        lines: ['ROLL OVER LIT ★ STAR', 'TO SPOT #25 OR #10', 'FREE ON BINGO CARD!', 'RETURN SHOOTS AGAIN.'],
        cta: 'CLICK CARD FOR RULES', accent: '#1d4c8f'
      }
    ]
  }
};
