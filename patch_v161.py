# ... existing code ...
# =============================================================================
# 1. NEW TABLE CONFIG: BALLY 1962 FLIPPER SQUARES (Flippers + Magic Squares A-D)
# =============================================================================
TABLE_FLIPPER_SQUARES = r"""
import flipperBingo1961 from '../flipper-bingo-1961/config.js';

export default {
  id: 'flipper-squares-1962',
  name: 'FLIPPER SQUARES',
  manufacturer: 'BALLY 1962',
  artStyle: 'vegas',
  description: 'Working Left & Right mechanical flippers paired with 4 clockwise-rotating corner squares (A, B, C, D) around fixed #16!',
# ... existing code ...
  // Reuses the proven 1961 Flipper Bingo playfield geometry, flippers & outhole
  geometry: {
    ...flipperBingo1961.geometry,
    apronCards: [
      {
        id: 'magic', x: 26, y: 654, w: 132, h: 88,
        title: 'FLIPPER SQUARES • 1962',
        lines: ['USE L & R FLIPPERS TO', 'AIM FOR 1-25 HOLES &', 'ROTATE SQUARES A-D', 'AROUND FIXED #16!'],
        cta: 'CLICK CARD FOR RULES', accent: '#6d1b85'
      },
      {
        id: 'stars', x: 270, y: 654, w: 132, h: 88,
        title: 'STAR SPOTS & OUTHOLE',
        lines: ['ROLL OVER LIT ★ STAR', 'TO SPOT #25 OR #10.', 'DON\'T DRAIN BETWEEN', 'THE FLIPPERS!'],
        cta: 'CLICK CARD FOR RULES', accent: '#9e1938'
      }
    ]
  }
};
"""

# Also write a clean 1961 Flipper Bingo config with under-flipper drain guides & outhole posts
TABLE_FLIPPER_BINGO_1961 = r"""
export default {
  id: 'flipper-bingo-1961',
  name: 'FLIPPER BINGO',
  manufacturer: 'BALLY 1961',
  artStyle: 'arcade',
  description: '5-ball 1-25 Bingo with working Left & Right mechanical flippers! Aim shots back up the table and keep the ball out of the center outhole.',

  theme: {
    glassBg: 'linear-gradient(180deg, #0d4a3a 0%, #156b53 38%, #104d3c 72%, #082b22 100%)',
    marqueeBg: 'linear-gradient(180deg, #c26a11 0%, #8f4608 55%, #5c2b04 100%)'
  },

  assets: {
    backglassImage: null,
    playfieldImage: null
  },

  payouts: { 3: 4, 4: 16, 5: 75 },
  oddsSteps: [1, 2, 3, 5],

  features: {
    magicLines: true,
    magicSquares: false,
    flippers: true,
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
      { y: 192, xs: [64, 114, 164, 214, 264, 314, 364], nums: [1, 2, 3, 4, 5, 6, 7], colors: ['red','red','amber','amber','amber','amber','red'] },
      { y: 274, xs: [82, 134, 187, 240, 293, 346], nums: [8, 9, 10, 11, 12, 13], colors: ['amber','red','amber','amber','red','amber'] },
      { y: 356, xs: [100, 157, 214, 271, 328], nums: [14, 15, 16, 17, 18], colors: ['red','red','red','red','red'] },
      { y: 438, xs: [122, 183, 245, 306], nums: [19, 20, 21, 22], colors: ['red','red','red','red'] },
      { y: 516, xs: [156, 214, 272], nums: [23, 24, 25], colors: ['red','red','red'] }
    ],

    returnHole: { x: 214, y: 696, r: 15.0, isOuthole: true },

    starTargets: [
      { id: 'spot25', num: 25, x: 74, y: 452, r: 18, label: 'SPOTS 25' },
      { id: 'spot10', num: 10, x: 350, y: 452, r: 18, label: 'SPOTS 10' }
    ],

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

    posts: [
      { x: 152, y: 82, r: 6.0, color: 'yellow' },
      { x: 212, y: 72, r: 6.0, color: 'yellow' },
      { x: 272, y: 82, r: 6.0, color: 'yellow' },
      { x: 120, y: 124, r: 6.0, color: 'yellow' },
      { x: 182, y: 116, r: 6.0, color: 'yellow' },
      { x: 242, y: 116, r: 6.0, color: 'yellow' },
      { x: 304, y: 124, r: 6.0, color: 'yellow' },
      { x: 82, y: 150, r: 6.0, color: 'yellow' },
      { x: 342, y: 150, r: 6.0, color: 'yellow' },
      { x: 35, y: 178, r: 10.5, color: 'red' },
      { x: 29, y: 270, r: 7.8, color: 'red' },
      { x: 395, y: 270, r: 7.8, color: 'red' },
      { x: 29, y: 368, r: 7.8, color: 'yellow' },
      { x: 395, y: 368, r: 7.8, color: 'yellow' },
      { x: 92, y: 234, r: 5.4, color: 'yellow' },
      { x: 142, y: 234, r: 5.4, color: 'yellow' },
      { x: 192, y: 234, r: 5.4, color: 'yellow' },
      { x: 242, y: 234, r: 5.4, color: 'yellow' },
      { x: 292, y: 234, r: 5.4, color: 'yellow' },
      { x: 340, y: 234, r: 5.4, color: 'yellow' },
      { x: 68, y: 316, r: 7.6, color: 'red' },
      { x: 142, y: 316, r: 5.4, color: 'yellow' },
      { x: 214, y: 316, r: 5.4, color: 'yellow' },
      { x: 286, y: 316, r: 5.4, color: 'yellow' },
      { x: 360, y: 316, r: 7.6, color: 'red' },
      { x: 88, y: 398, r: 7.6, color: 'red' },
      { x: 168, y: 398, r: 6.2, color: 'red' },
      { x: 260, y: 398, r: 6.2, color: 'red' },
      { x: 340, y: 398, r: 7.6, color: 'red' },
      { x: 92, y: 542, r: 9.0, color: 'red' },
      { x: 336, y: 542, r: 9.0, color: 'red' },
      // Skinny guide stoppers flanking the OUTHOLE to funnel missed balls straight down
      { x: 190, y: 688, r: 4.4, color: 'yellow' },
      { x: 238, y: 688, r: 4.4, color: 'yellow' }
    ],

    // Side rails angle into flipper pivots AND continue underneath into the OUTHOLE
    wallSegments: [
      { x1: 24, y1: 205, x2: 24, y2: 540 },
      { x1: 24, y1: 540, x2: 122, y2: 618 },
      { x1: 126, y1: 632, x2: 198, y2: 696 },
      { x1: 404, y1: 205, x2: 404, y2: 540 },
      { x1: 404, y1: 540, x2: 306, y2: 618 },
      { x1: 302, y1: 632, x2: 230, y2: 696 }
    ],

    apronCards: [
      {
        id: 'magic', x: 26, y: 654, w: 132, h: 88,
        title: '5 BALLS • FLIPPER BINGO',
        lines: ['USE L & R FLIPPERS', '(Z / SHIFT OR BUTTONS)', 'TO SHOOT BACK INTO', '1-25 HOLES!'],
        cta: 'CLICK CARD FOR RULES', accent: '#0d5e48'
      },
      {
        id: 'stars', x: 270, y: 654, w: 132, h: 88,
        title: 'STAR SPOTS & OUTHOLE',
        lines: ['ROLL OVER LIT ★ STAR', 'TO SPOT #25 OR #10.', 'DON\'T DRAIN BETWEEN', 'THE FLIPPERS!'],
        cta: 'CLICK CARD FOR RULES', accent: '#9e4709'
      }
    ]
  }
};
"""

# =============================================================================
# 2. UPDATED TABLE REGISTRY (All 4 Vintage Tables)
# =============================================================================
# ... existing code ...
  <script type="module" src="./js/main.js?v=1.6.1"></script>
</body>
</html>
"""


def main() -> None:
    if not WWW_DIR.is_dir():
        print(f"Error: {WWW_DIR} not found!", file=sys.stderr)
        sys.exit(1)

    print("Applying v1.6.1 (Flipper Squares, Drain Guides & Design Credits)...")
    write_file("tables/flipper-bingo-1961/config.js", TABLE_FLIPPER_BINGO_1961)
    write_file("tables/flipper-squares-1962/config.js", TABLE_FLIPPER_SQUARES)
    write_file("tables/registry.js", TABLE_REGISTRY)
    write_file("js/engine/renderer.js", RENDERER_JS)
    write_file("index.html", INDEX_HTML)

    print("\n✅ Updated to v1.6.1! Now run:")
    print('  ./Deploy.sh push "v1.6.1: Add Flipper Squares, drain guides, and design credits"')


if __name__ == "__main__":
    main()