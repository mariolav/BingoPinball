export default {
  id: 'silver-comet-1974',
  name: 'SILVER COMET',
  manufacturer: 'CLASSIC 1974',
  mode: 'pinball',
  artStyle: 'pinball70s',
  description: '1970s Electromechanical Pinball (Non-Bingo)! 3 Pop Bumpers, A-B-C Top Lanes, 5-Bank Drop Targets, Kickout Saucer, Slingshots & 5-Reel Score Glass.',

  theme: {
    glassBg: 'linear-gradient(180deg, #1b1038 0%, #311a5c 42%, #1d123d 76%, #0f0824 100%)',
    marqueeBg: 'linear-gradient(180deg, #c93818 0%, #8f1d0e 55%, #540c06 100%)'
  },

  assets: {
    backglassImage: null,
    playfieldImage: null
  },

  payouts: { 3: 0, 4: 0, 5: 0 },
  oddsSteps: [1],

  features: {
    pinball: true,
    flippers: true,
    magicLines: false,
    magicSquares: false,
    ballsPerGame: 5,
    extraBallsMax: 0
  },

  geometry: {
    PF_W: 460,
    PF_H: 760,
    LANE_X: 412,
    LANE_CENTER: 434,
    GATE_PIVOT_Y: 158,
    BALL_R: 9.0,
    HOLE_R: 12.8,

    // No 1-25 Bingo holes on classic pinball
    holeRows: [],

    // Center OUTHOLE below the flippers
    returnHole: { x: 214, y: 696, r: 15.0, isOuthole: true },

    starTargets: [],

    // Top A-B-C Rollover Lanes
    rolloverLanes: [
      { id: 'A', label: 'A', x: 152, y: 128, r: 14 },
      { id: 'B', label: 'B', x: 204, y: 128, r: 14 },
      { id: 'C', label: 'C', x: 256, y: 128, r: 14 }
    ],

    // 3 Active Pop Bumpers in classic triangle formation
    popBumpers: [
      { id: 'pb1', x: 142, y: 236, r: 21, color: '#e63928', cap: '#fff1a8', points: 100 },
      { id: 'pb2', x: 282, y: 236, r: 21, color: '#288ce6', cap: '#d6f4ff', points: 100 },
      { id: 'pb3', x: 212, y: 314, r: 21, color: '#f09e1f', cap: '#fff5c2', points: 100 }
    ],

    // 5-Bank Drop Targets along the left side (classic right-flipper shot!)
    dropTargets: [
      { id: 0, x: 54, y: 280, r: 10.5, points: 500 },
      { id: 1, x: 59, y: 312, r: 10.5, points: 500 },
      { id: 2, x: 64, y: 344, r: 10.5, points: 500 },
      { id: 3, x: 69, y: 376, r: 10.5, points: 500 },
      { id: 4, x: 74, y: 408, r: 10.5, points: 500 }
    ],

    // Mid-Right Kickout Saucer (classic left-flipper shot!)
    saucer: {
      x: 342,
      y: 336,
      r: 15.5,
      points: 1000,
      ejectVx: -5.6,
      ejectVy: 3.1
    },

    // Left & Right Triangular Slingshot Kickers above the flippers
    slingshots: [
      {
        side: 'left',
        ax: 66, ay: 472,
        bx: 112, by: 546,
        cx: 66, cy: 534,
        kickX: 4.8, kickY: -3.2,
        points: 10
      },
      {
        side: 'right',
        ax: 362, ay: 472,
        bx: 316, by: 546,
        cx: 362, cy: 534,
        kickX: -4.8, kickY: -3.2,
        points: 10
      }
    ],

    // Left & Right Mechanical Flippers
    flippers: [
      {
        side: 'left',
        x: 126, y: 622,
        length: 66,
        restAngle: 0.44,
        activeAngle: -0.52
      },
      {
        side: 'right',
        x: 302, y: 622,
        length: 66,
        restAngle: Math.PI - 0.44,
        activeAngle: Math.PI + 0.52
      }
    ],

    // Guide posts (including upper-left adjustable rubber stopper at 43, 148)
    posts: [
      { x: 43, y: 148, r: 10.5, color: 'red' },
      { x: 126, y: 104, r: 5.5, color: 'yellow' },
      { x: 178, y: 104, r: 5.5, color: 'yellow' },
      { x: 230, y: 104, r: 5.5, color: 'yellow' },
      { x: 282, y: 104, r: 5.5, color: 'yellow' },
      { x: 126, y: 156, r: 5.5, color: 'yellow' },
      { x: 178, y: 156, r: 5.5, color: 'yellow' },
      { x: 230, y: 156, r: 5.5, color: 'yellow' },
      { x: 282, y: 156, r: 5.5, color: 'yellow' },
      { x: 344, y: 186, r: 7.5, color: 'red' },
      { x: 374, y: 266, r: 7.5, color: 'yellow' },
      { x: 368, y: 404, r: 8.0, color: 'red' },
      { x: 64, y: 444, r: 7.5, color: 'yellow' }
    ],

    // Outer walls, A-B-C lane dividers, slingshot side walls, and under-flipper funnel
    wallSegments: [
      // Outer left & right rails + wide-mouth outhole funnel
      { x1: 24, y1: 205, x2: 24, y2: 540 },
      { x1: 24, y1: 540, x2: 122, y2: 618 },
      { x1: 122, y1: 626, x2: 202, y2: 688 },
      { x1: 404, y1: 205, x2: 404, y2: 540 },
      { x1: 404, y1: 540, x2: 306, y2: 618 },
      { x1: 306, y1: 626, x2: 226, y2: 688 },
      // Top A-B-C lane divider walls
      { x1: 126, y1: 104, x2: 126, y2: 156 },
      { x1: 178, y1: 104, x2: 178, y2: 156 },
      { x1: 230, y1: 104, x2: 230, y2: 156 },
      { x1: 282, y1: 104, x2: 282, y2: 156 },
      // Slingshot passive back/bottom edges
      { x1: 66, y1: 472, x2: 66, y2: 534 },
      { x1: 66, y1: 534, x2: 112, y2: 546 },
      { x1: 362, y1: 472, x2: 362, y2: 534 },
      { x1: 362, y1: 534, x2: 316, y2: 546 }
    ],

    apronCards: [
      {
        id: 'magic', x: 26, y: 676, w: 122, h: 74,
        title: 'SILVER COMET • 1974',
        lines: ['LIGHT A-B-C LANES', 'FOR 2X-5X BONUS.', 'CLEAR 5 DROP TARGETS', 'FOR 5,000 & EXTRA BALL!'],
        cta: '5 BALLS PER GAME', accent: '#7c24a8'
      },
      {
        id: 'stars', x: 286, y: 676, w: 122, h: 74,
        title: 'SAUCER & BUMPERS',
        lines: ['POP BUMPERS: 100 PTS', 'SAUCER: 1,000 + BONUS', 'SLINGSHOTS: 10 PTS', 'Z / SHIFT TO FLIP'],
        cta: 'CLICK FOR RULES', accent: '#b83214'
      }
    ]
  }
};
