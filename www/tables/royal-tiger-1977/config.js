export default {
  id: 'royal-tiger-1977',
  name: 'ROYAL TIGER',
  manufacturer: 'BALLY 1977 STYLE',
  mode: 'pinball',
  artStyle: 'royalTiger',
  description: 'Deluxe 1977 Bally Mata Hari-inspired Pinball (999,999 max)! Symmetrical Left & Right 4-Bank Drop Targets, Left Orbit Spinner, 3 Starburst Pop Bumpers, Inlanes/Outlanes, Playfield Bonus Ladder & Saucer.',

  theme: {
    glassBg: 'linear-gradient(180deg, #3b0912 0%, #6e121f 40%, #2a0a16 78%, #12040a 100%)',
    marqueeBg: 'linear-gradient(180deg, #d9381e 0%, #991810 55%, #590a06 100%)'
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

    holeRows: [],

    // Center OUTHOLE below the flippers
    returnHole: { x: 214, y: 696, r: 15.0, isOuthole: true },

    starTargets: [],

    // Top A-B-C Rollover Lanes
    rolloverLanes: [
      { id: 'A', label: 'A', x: 162, y: 118, r: 13 },
      { id: 'B', label: 'B', x: 214, y: 112, r: 13 },
      { id: 'C', label: 'C', x: 266, y: 118, r: 13 }
    ],

    // Left Orbit Whirring Spinner
    spinner: {
      x: 56,
      y: 222,
      w: 28,
      points: 100
    },

    // Left & Right Outlane Rollover Triggers
    outlanes: [
      { id: 'L_OUT', x: 40, y: 546, r: 12, points: 1000, kickback: true },
      { id: 'R_OUT', x: 388, y: 546, r: 12, points: 1000, kickback: false }
    ],

    // 3 Ornate Starburst Pop Bumpers in tight upper triangle
    popBumpers: [
      { id: 'pb1', x: 152, y: 212, r: 21, color: '#e62e24', cap: '#fff5c2', points: 100 },
      { id: 'pb2', x: 276, y: 212, r: 21, color: '#e62e24', cap: '#fff5c2', points: 100 },
      { id: 'pb3', x: 214, y: 274, r: 21, color: '#f09c16', cap: '#fff8d4', points: 100 }
    ],

    // Symmetrical Angled 4-Bank Drop Targets (Left: 0-3, Right: 4-7)
    dropTargets: [
      { id: 0, bank: 'left',  x: 102, y: 268, r: 9.8, points: 500 },
      { id: 1, bank: 'left',  x: 112, y: 298, r: 9.8, points: 500 },
      { id: 2, bank: 'left',  x: 122, y: 328, r: 9.8, points: 500 },
      { id: 3, bank: 'left',  x: 132, y: 358, r: 9.8, points: 500 },
      { id: 4, bank: 'right', x: 326, y: 268, r: 9.8, points: 500 },
      { id: 5, bank: 'right', x: 316, y: 298, r: 9.8, points: 500 },
      { id: 6, bank: 'right', x: 306, y: 328, r: 9.8, points: 500 },
      { id: 7, bank: 'right', x: 296, y: 358, r: 9.8, points: 500 }
    ],

    // Mid-Right Kickout Saucer below right drop bank
    saucer: {
      x: 344,
      y: 416,
      r: 15.0,
      points: 1000,
      ejectVx: -5.4,
      ejectVy: 2.6
    },

    // Left & Right Glowing Triangular Slingshot Kickers above the flippers
    slingshots: [
      {
        side: 'left',
        ax: 82, ay: 472,
        bx: 122, by: 548,
        cx: 82, cy: 536,
        kickX: 5.0, kickY: -3.4,
        points: 10
      },
      {
        side: 'right',
        ax: 346, ay: 472,
        bx: 306, by: 548,
        cx: 346, cy: 536,
        kickX: -5.0, kickY: -3.4,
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
      { x: 136, y: 94, r: 5.2, color: 'yellow' },
      { x: 188, y: 88, r: 5.2, color: 'yellow' },
      { x: 240, y: 88, r: 5.2, color: 'yellow' },
      { x: 292, y: 94, r: 5.2, color: 'yellow' },
      { x: 136, y: 146, r: 5.2, color: 'yellow' },
      { x: 188, y: 142, r: 5.2, color: 'yellow' },
      { x: 240, y: 142, r: 5.2, color: 'yellow' },
      { x: 292, y: 146, r: 5.2, color: 'yellow' },
      { x: 350, y: 178, r: 7.5, color: 'red' },
      { x: 70, y: 398, r: 7.5, color: 'red' },
      { x: 56, y: 468, r: 5.6, color: 'yellow' },
      { x: 372, y: 468, r: 5.6, color: 'yellow' }
    ],

    // Outer walls, A-B-C dividers, inlane/outlane dividers, slingshot backs, and outhole funnel
    wallSegments: [
      { x1: 24, y1: 205, x2: 24, y2: 572 },
      { x1: 24, y1: 572, x2: 122, y2: 654 },
      { x1: 122, y1: 654, x2: 200, y2: 690 },
      { x1: 404, y1: 205, x2: 404, y2: 572 },
      { x1: 404, y1: 572, x2: 306, y2: 654 },
      { x1: 306, y1: 654, x2: 228, y2: 690 },
      { x1: 56, y1: 468, x2: 56, y2: 552 },
      { x1: 56, y1: 552, x2: 122, y2: 614 },
      { x1: 372, y1: 468, x2: 372, y2: 552 },
      { x1: 372, y1: 552, x2: 306, y2: 614 },
      { x1: 136, y1: 94, x2: 136, y2: 146 },
      { x1: 188, y1: 88, x2: 188, y2: 142 },
      { x1: 240, y1: 88, x2: 240, y2: 142 },
      { x1: 292, y1: 94, x2: 292, y2: 146 },
      { x1: 82, y1: 472, x2: 82, y2: 536 },
      { x1: 82, y1: 536, x2: 122, y2: 548 },
      { x1: 346, y1: 472, x2: 346, y2: 536 },
      { x1: 346, y1: 536, x2: 306, y2: 548 }
    ],

    apronCards: [
      {
        id: 'magic', x: 26, y: 676, w: 122, h: 74,
        title: 'ROYAL TIGER • 1977',
        lines: ['CLEAR L OR R 4-BANK', 'FOR 5,000 + EXTRA BALL!', 'RIP LEFT SPINNER &', 'LIGHT A-B-C FOR 5X!'],
        cta: '5 BALLS • 999,999 MAX', accent: '#9e1924'
      },
      {
        id: 'stars', x: 286, y: 676, w: 122, h: 74,
        title: 'LIGHTS & BONUS',
        lines: ['POP BUMPERS: 100 PTS', 'SAUCER: 1,000 + BONUS', 'OUTLANES: 1,000 PTS', 'Z / SHIFT TO FLIP'],
        cta: 'CLICK FOR RULES', accent: '#b83214'
      }
    ]
  }
};
