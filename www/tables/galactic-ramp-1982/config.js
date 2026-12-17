export default {
  id: 'galactic-ramp-1982',
  name: 'GALACTIC RAMP',
  manufacturer: 'SPACE ARCADE 1982',
  mode: 'pinball',
  artStyle: 'galacticRamp',
  description: 'Modern-vector Space Pinball with an Elevated Wireform Ramp, 3rd Upper Mini-Flipper, Glowing Center Bonus Wheel, Nebula Pop Bumpers, Spinner & Kickback!',

  theme: {
    glassBg: 'linear-gradient(180deg, #0b1622 0%, #162b3d 42%, #1d2238 78%, #0a0d17 100%)',
    marqueeBg: 'linear-gradient(180deg, #c73232 0%, #8a1924 55%, #4a0c14 100%)'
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
    LANE_X: 420,
    LANE_CENTER: 434,
    GATE_PIVOT_Y: 158,
    BALL_R: 9.0,
    HOLE_R: 12.8,

    holeRows: [],

    // Center OUTHOLE below flippers
    returnHole: { x: 214, y: 696, r: 15.0, isOuthole: true },

    starTargets: [],

    // Elevated Chrome Wireform Ramp (rides OVER the playfield & drops onto right inlane!)
    wireRamps: [
      {
        id: 'galaxy_ramp',
        label: 'WARP RAMP',
        entryX: 112,
        entryY: 316,
        entryR: 22,
        minEntryVy: -3.6,
        points: 2500,
        exitVx: -0.35,
        exitVy: 3.4,
        // Control points from ramp mouth -> upper-left loop -> sweeping diagonal across wheel -> right inlane
        path: [
          { x: 112, y: 316 },
          { x: 126, y: 244 },
          { x: 96,  y: 162 },
          { x: 54,  y: 126 },
          { x: 74,  y: 78  },
          { x: 142, y: 74  },
          { x: 164, y: 126 },
          { x: 120, y: 186 },
          { x: 114, y: 272 },
          { x: 172, y: 374 },
          { x: 266, y: 454 },
          { x: 356, y: 492 }
        ]
      }
    ],

    // Top A-B-C Rollover Lanes
    rolloverLanes: [
      { id: 'A', label: 'A', x: 188, y: 112, r: 12.5 },
      { id: 'B', label: 'B', x: 234, y: 108, r: 12.5 },
      { id: 'C', label: 'C', x: 280, y: 114, r: 12.5 }
    ],

    // Left Orbit Whirring Spinner
    spinner: {
      x: 56,
      y: 248,
      w: 28,
      points: 100
    },

    // Left & Right Outlane Rollovers (Left has 1x-per-ball Kickback Ejector)
    outlanes: [
      { id: 'L_OUT', x: 40, y: 546, r: 12, points: 1000, kickback: true },
      { id: 'R_OUT', x: 388, y: 546, r: 12, points: 1000, kickback: false }
    ],

    // 3 Nebula Pop Bumpers clustered in upper-center
    popBumpers: [
      { id: 'pb1', x: 204, y: 196, r: 20, color: '#e63946', cap: '#fff5d6', points: 100 },
      { id: 'pb2', x: 274, y: 198, r: 20, color: '#f4a261', cap: '#fff5d6', points: 100 },
      { id: 'pb3', x: 238, y: 256, r: 20, color: '#2ec4b6', cap: '#e0fbfc', points: 100 }
    ],

    // Right 4-Bank Drop Targets (aimed cleanly from both main flippers & upper mini-flipper!)
    dropTargets: [
      { id: 0, bank: 'right', x: 342, y: 244, r: 9.8, points: 500 },
      { id: 1, bank: 'right', x: 334, y: 274, r: 9.8, points: 500 },
      { id: 2, bank: 'right', x: 326, y: 304, r: 9.8, points: 500 },
      { id: 3, bank: 'right', x: 318, y: 334, r: 9.8, points: 500 }
    ],

    // Center-Upper Kickout Saucer (Warp Core)
    saucer: {
      x: 214,
      y: 338,
      r: 15.0,
      points: 1000,
      label: 'WARP CORE 1K',
      ejectVx: -3.2,
      ejectVy: 4.2
    },

    // Left & Right Triangular Slingshot Kickers
    slingshots: [
      {
        side: 'left',
        ax: 82, ay: 484,
        bx: 122, by: 554,
        cx: 82, cy: 542,
        kickX: 5.0, kickY: -3.4,
        points: 10
      },
      {
        side: 'right',
        ax: 346, ay: 484,
        bx: 306, by: 554,
        cx: 346, cy: 542,
        kickX: -5.0, kickY: -3.4,
        points: 10
      }
    ],

    // Main Left & Right Flippers + 3rd Upper-Left Mini-Flipper!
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
      },
      {
        side: 'left',
        x: 42, y: 408,
        length: 44,
        restAngle: 0.58,
        activeAngle: -0.42
      }
    ],

    // Guide posts
    posts: [
      { x: 43, y: 148, r: 10.5, color: 'red' },
      { x: 164, y: 92, r: 5.0, color: 'yellow' },
      { x: 211, y: 86, r: 5.0, color: 'yellow' },
      { x: 257, y: 86, r: 5.0, color: 'yellow' },
      { x: 304, y: 94, r: 5.0, color: 'yellow' },
      { x: 164, y: 138, r: 5.0, color: 'yellow' },
      { x: 211, y: 134, r: 5.0, color: 'yellow' },
      { x: 257, y: 134, r: 5.0, color: 'yellow' },
      { x: 304, y: 138, r: 5.0, color: 'yellow' },
      { x: 364, y: 184, r: 7.4, color: 'red' },
      { x: 372, y: 410, r: 7.4, color: 'red' },
      { x: 56, y: 478, r: 5.4, color: 'yellow' },
      { x: 372, y: 478, r: 5.4, color: 'yellow' }
    ],

    // Playfield walls, inlanes/outlanes, A-B-C dividers, slingshot backs
    wallSegments: [
      { x1: 24, y1: 205, x2: 24, y2: 594 },
      { x1: 24, y1: 594, x2: 122, y2: 668 },
      { x1: 122, y1: 668, x2: 198, y2: 694 },
      { x1: 404, y1: 205, x2: 404, y2: 594 },
      { x1: 404, y1: 594, x2: 306, y2: 668 },
      { x1: 306, y1: 668, x2: 230, y2: 694 },
      // Inlane / Outlane chrome guides
      { x1: 56, y1: 478, x2: 56, y2: 552 },
      { x1: 56, y1: 552, x2: 120, y2: 610 },
      { x1: 372, y1: 478, x2: 372, y2: 552 },
      { x1: 372, y1: 552, x2: 308, y2: 610 },
      // A-B-C lane dividers
      { x1: 164, y1: 92, x2: 164, y2: 138 },
      { x1: 211, y1: 86, x2: 211, y2: 134 },
      { x1: 257, y1: 86, x2: 257, y2: 134 },
      { x1: 304, y1: 94, x2: 304, y2: 138 },
      // Slingshot passive backs
      { x1: 82, y1: 484, x2: 82, y2: 542 },
      { x1: 82, y1: 542, x2: 122, y2: 554 },
      { x1: 346, y1: 484, x2: 346, y2: 542 },
      { x1: 346, y1: 542, x2: 306, y2: 554 }
    ],

    bottomCover: {
      enabled: true,
      style: 'match',
      pts: [
        { x: 22, y: 604 },
        { x: 122, y: 670 },
        { x: 192, y: 712 },
        { x: 236, y: 712 },
        { x: 306, y: 670 },
        { x: 406, y: 604 }
      ],
      curveDy: 24
    },

    apronCards: [
      {
        id: 'magic', x: 28, y: 698, w: 122, h: 58,
        title: 'GALACTIC RAMP • 1982',
        lines: ['SHOOT LEFT WARP RAMP', 'FOR +2,500 + 2K BONUS!', 'USE UPPER MINI-FLIPPER', 'TO CLEAR DROP BANK!'],
        cta: '5 BALLS • 999,999 MAX', accent: '#c73232'
      },
      {
        id: 'stars', x: 278, y: 698, w: 122, h: 58,
        title: 'GALAXY BONUS WHEEL',
        lines: ['CENTER WHEEL LIGHTS', '1K-10K & 2X/3X/5X!', 'LEFT OUTLANE KICKBACK', 'Z / SHIFT TO FLIP'],
        cta: 'CLICK FOR RULES', accent: '#1d6f8a'
      }
    ]
  }
};
