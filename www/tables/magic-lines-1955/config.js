export default {
  id: 'magic-lines-1955',
  name: 'MAGIC LINES',
  manufacturer: 'BALLY 1955',
  description: 'Classic 5-ball 1–25 Bingo Pinball with 3 Magic Lines sliding columns, Star Spots (#25 & #10), and 3 Extra Balls.',

  theme: {
    glassBg: 'linear-gradient(180deg, #1b6d67 0%, #24847a 36%, #1f766d 68%, #154e48 100%)',
    marqueeBg: 'linear-gradient(180deg, #9c1614 0%, #730e0c 55%, #510908 100%)'
  },

  // Drop custom images into ./tables/magic-lines-1955/assets/ and set paths here when ready
  assets: {
    backglassImage: null,
    playfieldImage: null
  },

  payouts: { 3: 4, 4: 16, 5: 75 },
  oddsSteps: [1, 2, 3, 5],

  features: {
    magicLines: true,
    starSpots: [25, 10],
    extraBallsMax: 3
  },

  geometry: {
    PF_W: 460,
    PF_H: 760,
    LANE_X: 412,
    LANE_CENTER: 434,
    GATE_PIVOT_Y: 158,
    BALL_R: 9.0,
    HOLE_R: 12.8,

    holeRows: [
      { y: 205, xs: [64, 114, 164, 214, 264, 314, 364], nums: [1, 2, 3, 4, 5, 6, 7], colors: ['red','red','amber','amber','amber','amber','red'] },
      { y: 296, xs: [82, 134, 187, 240, 293, 346], nums: [8, 9, 10, 11, 12, 13], colors: ['amber','red','amber','amber','red','amber'] },
      { y: 392, xs: [100, 157, 214, 271, 328], nums: [14, 15, 16, 17, 18], colors: ['red','red','red','red','red'] },
      { y: 494, xs: [122, 183, 245, 306], nums: [19, 20, 21, 22], colors: ['red','red','red','red'] },
      { y: 582, xs: [156, 214, 272], nums: [23, 24, 25], colors: ['red','red','red'] }
    ],

    returnHole: { x: 214, y: 672, r: 14.5 },

    starTargets: [
      { id: 'spot25', num: 25, x: 74, y: 496, r: 19, label: 'SPOTS 25' },
      { id: 'spot10', num: 10, x: 350, y: 496, r: 19, label: 'SPOTS 10' }
    ],

    posts: [
      // Upper arch yellow deflection posts
      { x: 152, y: 82, r: 6.0, color: 'yellow' },
      { x: 212, y: 72, r: 6.0, color: 'yellow' },
      { x: 272, y: 82, r: 6.0, color: 'yellow' },
      { x: 120, y: 126, r: 6.0, color: 'yellow' },
      { x: 182, y: 118, r: 6.0, color: 'yellow' },
      { x: 242, y: 118, r: 6.0, color: 'yellow' },
      { x: 304, y: 126, r: 6.0, color: 'yellow' },
      { x: 82, y: 154, r: 6.0, color: 'yellow' },
      { x: 342, y: 154, r: 6.0, color: 'yellow' },
      // Upper-left corner cushion
      { x: 35, y: 178, r: 10.5, color: 'red' },
      // Flush side-rail cushions
      { x: 29, y: 278, r: 7.8, color: 'red' },
      { x: 395, y: 278, r: 7.8, color: 'red' },
      { x: 29, y: 386, r: 7.8, color: 'yellow' },
      { x: 395, y: 386, r: 7.8, color: 'yellow' },
      // Mid-field pins & bumpers
      { x: 92, y: 246, r: 5.4, color: 'yellow' },
      { x: 142, y: 246, r: 5.4, color: 'yellow' },
      { x: 192, y: 246, r: 5.4, color: 'yellow' },
      { x: 242, y: 246, r: 5.4, color: 'yellow' },
      { x: 292, y: 246, r: 5.4, color: 'yellow' },
      { x: 340, y: 246, r: 5.4, color: 'yellow' },
      { x: 114, y: 270, r: 6.4, color: 'red' },
      { x: 314, y: 270, r: 6.4, color: 'red' },
      { x: 68, y: 342, r: 7.8, color: 'red' },
      { x: 136, y: 342, r: 5.4, color: 'yellow' },
      { x: 190, y: 342, r: 5.4, color: 'yellow' },
      { x: 242, y: 342, r: 5.4, color: 'yellow' },
      { x: 294, y: 342, r: 5.4, color: 'yellow' },
      { x: 360, y: 342, r: 7.8, color: 'red' },
      { x: 84, y: 444, r: 7.8, color: 'red' },
      { x: 160, y: 444, r: 6.4, color: 'red' },
      { x: 214, y: 444, r: 6.4, color: 'red' },
      { x: 268, y: 444, r: 6.4, color: 'red' },
      { x: 344, y: 444, r: 7.8, color: 'red' },
      // Lower funnel inner bumpers
      { x: 124, y: 548, r: 7.8, color: 'red' },
      { x: 180, y: 548, r: 5.6, color: 'yellow' },
      { x: 248, y: 548, r: 5.6, color: 'yellow' },
      { x: 304, y: 548, r: 7.8, color: 'red' }
    ],

    wallSegments: [
      { x1: 24, y1: 205, x2: 24, y2: 520 },
      { x1: 24, y1: 520, x2: 194, y2: 674 },
      { x1: 404, y1: 205, x2: 404, y2: 520 },
      { x1: 404, y1: 520, x2: 234, y2: 674 }
    ],

    apronCards: [
      {
        id: 'magic', x: 26, y: 650, w: 132, h: 92,
        title: '5 BALLS • MAGIC LINES',
        lines: ['BET BEFORE BALL 1', 'TO RAISE ODDS & LIGHT', 'MAGIC LINES KNOBS.', 'SLIDE COLS 1-3 TO', 'LINE UP 3, 4 OR 5.'],
        cta: 'CLICK CARD FOR RULES', accent: '#b81d18'
      },
      {
        id: 'stars', x: 270, y: 650, w: 132, h: 92,
        title: 'STAR SPOTS & RETURN',
        lines: ['ROLL OVER LIT ★ STAR', 'TO SPOT #25 OR #10', 'FREE ON BINGO CARD!', 'RETURN SHOOTS AGAIN.'],
        cta: 'CLICK CARD FOR RULES', accent: '#1d4c8f'
      }
    ]
  }
};
