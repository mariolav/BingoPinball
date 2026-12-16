# ... existing code ...
def patch_index_html() -> None:
    """Update www/index.html to v3.3.3 with Preview Box, BALL button, Bottom Align & Same-Size."""
    html = read_text("index.html")
    html = re.sub(r"\bv\d+\.\d+\.\d+\b", "v3.3.3", html)
    html = re.sub(r"\?v=\d+\.\d+\.\d+", "?v=3.3.3", html)

    # Remove any old top-of-table #edAlignBar from #playfieldWrapper
# ... existing code ...
    if (ref.kind === 'wallLine' || ref.kind === 'wallEnd') {
      const curLen = Math.hypot(item.x2 - item.x1, item.y2 - item.y1);
      if (curLen < 0.001) return;
      const oldX1 = item.x1, oldY1 = item.y1;
      const oldX2 = item.x2, oldY2 = item.y2;
      const mx = (item.x1 + item.x2) / 2;
      const my = (item.y1 + item.y2) / 2;
      const ux = (item.x2 - item.x1) / curLen;
      const uy = (item.y2 - item.y1) / curLen;
      const half = targetVal / 2;
      item.x1 = Math.round(mx - ux * half);
      item.y1 = Math.round(my - uy * half);
      item.x2 = Math.round(mx + ux * half);
      item.y2 = Math.round(my + uy * half);

      // Keep any cap pins/posts seated on this line's endpoints attached to the resized line
      for (const p of (g.posts || [])) {
        if (Math.hypot(p.x - oldX1, p.y - oldY1) <= 4.5) {
          p.x = item.x1;
          p.y = item.y1;
        } else if (Math.hypot(p.x - oldX2, p.y - oldY2) <= 4.5) {
          p.x = item.x2;
          p.y = item.y2;
        }
      }
    } else if (ref.kind === 'slingBody' || ref.kind === 'slingCorner') {
# ... existing code ...
    # 9. Handle sizeMode clicks in onPointerDown() (anchored directly before alignMode!)
    if "if (sizeMode) {" not in code:
        code = code.replace(
            "if (!hit) return true;\n      const norm = {",
            "if (!hit || hit.kind === 'bgBottom') return true;\n      const norm = {",
            1,
        )
        size_click_block = """    // Multi-Select Same-Size Mode: click 2+ lines or parts to match their length/size
    if (sizeMode) {
      let hit = null;
      // If a line is already selected (or clicking right on a line), prioritize wallSegments for easy 4-line selection
      const preferLines = sizeSelection.some(s => s.kind === 'wallLine');
      if (preferLines) {
        const walls = g.wallSegments || [];
        for (let i = walls.length - 1; i >= 0; i--) {
          const w = walls[i];
          if (distToSegment(pt.x, pt.y, w.x1, w.y1, w.x2, w.y2) <= 14) {
            hit = { kind: 'wallLine', index: i };
            break;
          }
        }
      }
      if (!hit) hit = hitTest(pt);
      if (!hit || hit.kind === 'bgBottom') return true;
      const norm = {
        kind: hit.kind === 'wallEnd' ? 'wallLine' : (hit.kind === 'slingCorner' ? 'slingBody' : hit.kind),
        index: hit.index
      };
      const existingIdx = sizeSelection.findIndex(s => s.kind === norm.kind && s.index === norm.index);
      if (existingIdx >= 0) {
        sizeSelection.splice(existingIdx, 1);
        audio.playRelayClick(0.9);
      } else {
        sizeSelection.push(norm);
        audio.playRelayClick(1.25);
      }
      updateSizeBarUI();
      return true;
    }

    if (alignMode) {"""
        if "    if (alignMode) {" in code:
            code = code.replace("    if (alignMode) {", size_click_block, 1)
        else:
            print("  [WARN] Could not locate 'if (alignMode) {' in tableEditor.js!", file=sys.stderr)

    # 10. Dragging bgBottom updates g.bgBottomY live
# ... existing code ...
    code = code.replace(
        "!['wallLine', 'wallEnd', 'slingBody', 'slingCorner'].includes(selected.kind)",
        "!sizeMode && !alignMode && !['wallLine', 'wallEnd', 'slingBody', 'slingCorner', 'bgBottom'].includes(selected.kind)",
    )
    code = code.replace(
        "!['wallLine', 'wallEnd', 'slingBody', 'slingCorner', 'bgBottom'].includes(selected.kind)",
        "!sizeMode && !alignMode && !['wallLine', 'wallEnd', 'slingBody', 'slingCorner', 'bgBottom'].includes(selected.kind)",
    )
    code = code.replace("if (!alignMode && holdingTestBall)", "if (!alignMode && !sizeMode && holdingTestBall)")
# ... existing code ...
    print("Applying v3.3.3 — Fix Multi-Select Same-Size, Sync Line End-Posts & Visual Preview...")
    patch_index_html()
    patch_table_editor_js()
    patch_renderer_js()
    patch_apron_cards()

    print("\n✅ Updated to v3.3.3! Now run:")
    print('  ./Deploy.sh push "v3.3.3: Fix multi-select Same-Size & move line end-posts together"')


if __name__ == "__main__":
    main()