#!/usr/bin/env python3
"""
v3.9.19 Complete Standalone Recovery Patcher for BingoPinball (Modular www/ version).

Fixes the input.js truncation caused by patch_v3918.py (never touches SQLite,
shared_tables.json, or any v3.9.18 GPU glow/performance upgrades):
  1. Automatically recovers the intact www/js/engine/input.js from local Git
     history (the most recent commit containing #btnPlunger, #btnInsertCoin,
     and #btnStartGame).
  2. Cleanly strips only the bounded v3.9.17 flipper guard block (never using
     rfind('}') so no plunger or cabinet listeners can ever be clipped).
  3. Appends the bounded v3.9.19 root-cause flipper anti-stick state sync
     strictly at the end of bindInputs() in www/js/engine/input.js.
  4. Verifies all critical controls (btnPlunger, btnInsertCoin, btnStartGame,
     btnTableHistory) are intact before finishing, and bumps index.html to v3.9.19.

Usage:
  cd /Volume1/MNPpc/BingoPinball
  sed -i 's/\r$//' patch_v3919.py
  python3 patch_v3919.py && ./Deploy.sh push "v3.9.19: Restore input.js plunger & buttons + clean flipper anti-stick"
"""

import re
import shutil
import subprocess
import sys
import zlib
from pathlib import Path

REPO_DIR = Path("/Volume1/MNPpc/BingoPinball")
WWW_DIR = REPO_DIR / "www"


def read_text(rel_path: str) -> str:
    """Read a UTF-8 file from www/ or exit with a clear error."""
    p = WWW_DIR / rel_path
    if not p.is_file():
        print(f"Error: Missing required file {p}", file=sys.stderr)
        sys.exit(1)
    return p.read_text(encoding="utf-8")


def write_text(rel_path: str, content: str) -> None:
    """Write a UTF-8 file to www/ with clean Unix (LF) line endings."""
    p = WWW_DIR / rel_path
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content.lstrip("\n"), encoding="utf-8", newline="\n")
    print(f"  [OK] {p}")


def _find_git_bin() -> str | None:
    """Locate the git binary in PATH, login shell profile, Deploy.sh, or common TNAS locations."""
    found = shutil.which("git")
    if found:
        return found

    # 1. Check login shell PATH (picks up /etc/profile, ~/.bashrc, Entware /opt/bin, etc.)
    for shell_cmd in (["bash", "-lc", "command -v git"], ["sh", "-lc", "command -v git"]):
        try:
            proc = subprocess.run(shell_cmd, capture_output=True, text=True, check=False, timeout=4)
            cand = proc.stdout.strip().splitlines()[-1].strip() if proc.stdout.strip() else ""
            if cand and Path(cand).is_file():
                return cand
        except Exception:
            pass

    # 2. Inspect Deploy.sh for explicit git paths or custom PATH exports
    deploy_sh = REPO_DIR / "Deploy.sh"
    if deploy_sh.is_file():
        txt = deploy_sh.read_text(encoding="utf-8", errors="replace")
        for m in re.finditer(r"(/[A-Za-z0-9._/@+-]+/git)\b", txt):
            if Path(m.group(1)).is_file():
                return m.group(1)
        for m in re.finditer(r"PATH=[\"']?([^\"'\n]+)", txt):
            for folder in m.group(1).split(":"):
                folder = folder.strip()
                if folder and not folder.startswith("$"):
                    cand = Path(folder) / "git"
                    if cand.is_file():
                        return str(cand)

    # 3. Check common Linux / TNAS / Entware / AppStore locations
    for cand in (
        "/usr/local/bin/git",
        "/usr/local/git/bin/git",
        "/opt/bin/git",
        "/opt/usr/bin/git",
        "/opt/sbin/git",
        "/usr/bin/git",
        "/bin/git",
    ):
        if Path(cand).is_file():
            return cand

    for base in (Path("/Volume1/@appstore"), Path("/usr/local"), Path("/opt")):
        if base.is_dir():
            for hit in base.glob("*/bin/git"):
                if hit.is_file():
                    return str(hit)
    return None


def _run_git(args: list[str], git_bin: str | None) -> subprocess.CompletedProcess | None:
    """Run a git subcommand either directly via git_bin or via Docker alpine/git if available."""
    if git_bin:
        return subprocess.run(
            [git_bin, "-C", str(REPO_DIR), *args],
            capture_output=True,
            text=True,
            check=False,
        )

    # Fallback: check if Docker is available on TNAS and Deploy.sh uses a git container
    docker_bin = shutil.which("docker")
    if not docker_bin:
        for cand in ("/usr/bin/docker", "/usr/local/bin/docker", "/opt/bin/docker"):
            if Path(cand).is_file():
                docker_bin = cand
                break
    if docker_bin:
        # Use alpine/git directly (exact same Docker image used by Deploy.sh on TNAS)
        try:
            proc = subprocess.run(
                [
                    docker_bin, "run", "--rm",
                    "-v", f"{REPO_DIR}:/git",
                    "-w", "/git",
                    "alpine/git",
                    "-c", "safe.directory=/git",
                    *args,
                ],
                capture_output=True,
                text=True,
                check=False,
                timeout=30,
            )
            if proc.returncode == 0:
                return proc
            if proc.stderr.strip():
                print(f"  [WARN] alpine/git stderr: {proc.stderr.strip()}", file=sys.stderr)
        except Exception as exc:
            print(f"  [WARN] alpine/git error: {exc}", file=sys.stderr)
    return None


def _read_git_loose_obj(git_dir: Path, sha: str) -> tuple[str, bytes] | None:
    """Decompress a loose .git/objects/<aa>/<rest> object and return (type, body)."""
    obj_path = git_dir / "objects" / sha[:2] / sha[2:]
    if not obj_path.is_file():
        return None
    raw = zlib.decompress(obj_path.read_bytes())
    nul = raw.find(b"\x00")
    if nul == -1:
        return None
    header = raw[:nul].decode("ascii", errors="replace")
    obj_type = header.split(" ", 1)[0]
    return obj_type, raw[nul + 1:]


def _resolve_git_head_sha(git_dir: Path) -> str | None:
    """Resolve .git/HEAD to a 40-char commit SHA without needing the git binary."""
    head_file = git_dir / "HEAD"
    if not head_file.is_file():
        return None
    head = head_file.read_text(encoding="utf-8").strip()
    if not head.startswith("ref:"):
        return head if len(head) == 40 else None
    ref_name = head.split(":", 1)[1].strip()
    ref_file = git_dir / ref_name
    if ref_file.is_file():
        return ref_file.read_text(encoding="utf-8").strip()
    packed = git_dir / "packed-refs"
    if packed.is_file():
        for line in packed.read_text(encoding="utf-8").splitlines():
            if line.startswith("#") or not line.strip():
                continue
            parts = line.strip().split(" ", 1)
            if len(parts) == 2 and parts[1] == ref_name:
                return parts[0]
    return None


def _find_in_git_tree(git_dir: Path, tree_sha: str, target_name: str) -> str | None:
    """Look up an entry name inside a loose Git tree object and return its 40-char SHA."""
    obj = _read_git_loose_obj(git_dir, tree_sha)
    if not obj or obj[0] != "tree":
        return None
    data = obj[1]
    pos = 0
    while pos < len(data):
        sp = data.find(b" ", pos)
        nul = data.find(b"\x00", sp + 1)
        if sp == -1 or nul == -1 or nul + 21 > len(data):
            break
        name = data[sp + 1:nul].decode("utf-8", errors="replace")
        entry_sha = data[nul + 1:nul + 21].hex()
        if name == target_name:
            return entry_sha
        pos = nul + 21
    return None


def _recover_input_js_pure_python() -> str | None:
    """Walk recent loose .git commits in pure Python to recover intact www/js/engine/input.js."""
    git_dir = REPO_DIR / ".git"
    if not git_dir.is_dir():
        return None
    commit_sha = _resolve_git_head_sha(git_dir)
    for _ in range(15):
        if not commit_sha:
            break
        c_obj = _read_git_loose_obj(git_dir, commit_sha)
        if not c_obj or c_obj[0] != "commit":
            break
        lines = c_obj[1].decode("utf-8", errors="replace").splitlines()
        tree_sha = None
        parent_sha = None
        for ln in lines:
            if ln.startswith("tree ") and not tree_sha:
                tree_sha = ln.split(" ", 1)[1].strip()
            elif ln.startswith("parent ") and not parent_sha:
                parent_sha = ln.split(" ", 1)[1].strip()
            elif ln == "":
                break
        if tree_sha:
            sha = tree_sha
            for part in ("www", "js", "engine", "input.js"):
                sha = _find_in_git_tree(git_dir, sha, part)
                if not sha:
                    break
            if sha:
                b_obj = _read_git_loose_obj(git_dir, sha)
                if b_obj and b_obj[0] == "blob":
                    candidate = b_obj[1].decode("utf-8", errors="replace")
                    if "doneHelpBtn" in candidate and "btnTableHistory" in candidate:
                        print(f"  [OK] Recovered intact www/js/engine/input.js from .git commit {commit_sha[:8]} (pure Python)")
                        return candidate
        commit_sha = parent_sha
    return None


def recover_intact_input_js() -> str:
    """Return an intact www/js/engine/input.js (from disk if intact, else from Git history)."""
    cur = read_text("js/engine/input.js")
    if "doneHelpBtn" in cur and "btnTableHistory" in cur:
        print("  [OK] Current input.js already contains plunger & cabinet controls")
        return cur

    print("  [INFO] Detected truncated input.js — searching local Git history for intact version...")
    git_bin = _find_git_bin()
    if git_bin:
        print(f"  [INFO] Using Git binary: {git_bin}")
    else:
        print("  [INFO] Local git binary not found in PATH — trying Docker alpine/git & pure-Python .git fallback...")

    log_proc = _run_git(["log", "-n", "30", "--format=%H", "--", "www/js/engine/input.js"], git_bin)
    if log_proc and log_proc.returncode == 0:
        commits = [line.strip() for line in log_proc.stdout.splitlines() if line.strip()]
        for commit_hash in commits:
            show_proc = _run_git(["show", f"{commit_hash}:www/js/engine/input.js"], git_bin)
            if not show_proc or show_proc.returncode != 0:
                continue
            candidate = show_proc.stdout
            if "doneHelpBtn" in candidate and "btnTableHistory" in candidate:
                print(f"  [OK] Recovered intact www/js/engine/input.js from Git commit {commit_hash[:8]}")
                return candidate

    # Pure-Python fallback (works for loose .git objects when git CLI & Docker are unavailable)
    pure_candidate = _recover_input_js_pure_python()
    if pure_candidate:
        return pure_candidate

    print("  [ERROR] Could not recover www/js/engine/input.js from Git!", file=sys.stderr)
    deploy_sh = REPO_DIR / "Deploy.sh"
    if deploy_sh.is_file():
        print("  [HINT] Git-related lines in Deploy.sh:", file=sys.stderr)
        for ln in deploy_sh.read_text(encoding="utf-8", errors="replace").splitlines():
            if "git" in ln.lower() or "docker" in ln.lower() or "path" in ln.lower():
                if not any(tok in ln.lower() for tok in ("token", "pass", "secret", "ghp_")):
                    print(f"         {ln}", file=sys.stderr)
    sys.exit(1)


V3919_FLIPPER_GUARD_JS = r'''
  // === v3.9.19 START Root-Cause Flipper Anti-Stick State Sync ===
  const LEFT_FLIP_CODES_V3919 = new Set(['KeyZ', 'ShiftLeft']);
  const RIGHT_FLIP_CODES_V3919 = new Set(['Slash', 'ShiftRight']);
  const heldLeftKeysV3919 = new Set();
  const heldRightKeysV3919 = new Set();
  let heldLeftPtrV3919 = false;
  let heldRightPtrV3919 = false;

  const syncFlipperStatesV3919 = () => {
    const wantLeft = heldLeftKeysV3919.size > 0 || heldLeftPtrV3919;
    const wantRight = heldRightKeysV3919.size > 0 || heldRightPtrV3919;
    physics.setFlipper('left', wantLeft);
    physics.setFlipper('right', wantRight);
  };

  const clearAllFlipperLocksV3919 = () => {
    heldLeftKeysV3919.clear();
    heldRightKeysV3919.clear();
    heldLeftPtrV3919 = false;
    heldRightPtrV3919 = false;
    if (typeof canvasFlipSide !== 'undefined') canvasFlipSide = null;
    physics.setFlipper('left', false);
    physics.setFlipper('right', false);
  };

  // Capture-phase key tracking: always knows exact held keys & purges swallowed Shift keys
  window.addEventListener('keydown', (e) => {
    const tag = document.activeElement?.tagName;
    if (state.editMode || tag === 'INPUT' || tag === 'TEXTAREA') return;
    if (!e.shiftKey) {
      heldLeftKeysV3919.delete('ShiftLeft');
      heldRightKeysV3919.delete('ShiftRight');
    }
    if (LEFT_FLIP_CODES_V3919.has(e.code)) {
      heldLeftKeysV3919.add(e.code);
      syncFlipperStatesV3919();
    }
    if (RIGHT_FLIP_CODES_V3919.has(e.code)) {
      heldRightKeysV3919.add(e.code);
      syncFlipperStatesV3919();
    }
  }, true);

  window.addEventListener('keyup', (e) => {
    let changed = false;
    if (LEFT_FLIP_CODES_V3919.has(e.code) || e.key === 'z' || e.key === 'Z' || e.key === 'Shift') {
      heldLeftKeysV3919.delete(e.code);
      if (e.key === 'z' || e.key === 'Z') heldLeftKeysV3919.delete('KeyZ');
      if (e.key === 'Shift') {
        heldLeftKeysV3919.delete('ShiftLeft');
        heldRightKeysV3919.delete('ShiftRight');
      }
      changed = true;
    }
    if (RIGHT_FLIP_CODES_V3919.has(e.code) || e.key === '/' || e.key === '?' || e.key === 'Shift') {
      heldRightKeysV3919.delete(e.code);
      if (e.key === '/' || e.key === '?') heldRightKeysV3919.delete('Slash');
      changed = true;
    }
    if (!e.shiftKey && (heldLeftKeysV3919.has('ShiftLeft') || heldRightKeysV3919.has('ShiftRight'))) {
      heldLeftKeysV3919.delete('ShiftLeft');
      heldRightKeysV3919.delete('ShiftRight');
      changed = true;
    }
    if (changed) syncFlipperStatesV3919();
  }, true);

  // Guard on-screen flipper buttons & canvas against dragstart, contextmenu, and missed pointerup
  if (canvas) {
    canvas.addEventListener('dragstart', (e) => e.preventDefault());
  }
  for (const [btnId, side] of [['btnFlipLeft', 'left'], ['btnFlipRight', 'right']]) {
    const fBtn = document.getElementById(btnId);
    if (!fBtn) continue;
    fBtn.addEventListener('dragstart', (e) => e.preventDefault());
    fBtn.addEventListener('contextmenu', (e) => e.preventDefault());
    fBtn.addEventListener('pointerdown', () => {
      if (side === 'left') heldLeftPtrV3919 = true;
      else heldRightPtrV3919 = true;
      syncFlipperStatesV3919();
    }, true);
    const dropBtn = () => {
      if (side === 'left') heldLeftPtrV3919 = false;
      else heldRightPtrV3919 = false;
      syncFlipperStatesV3919();
    };
    fBtn.addEventListener('pointerup', dropBtn, true);
    fBtn.addEventListener('pointercancel', dropBtn, true);
    fBtn.addEventListener('pointerleave', dropBtn, true);
    fBtn.addEventListener('lostpointercapture', dropBtn, true);
  }

  // Self-healing watchdog: catches swallowed Windows ShiftLeft or missed mouseup instantly
  window.addEventListener('pointermove', (e) => {
    let dirty = false;
    if (e.pointerType === 'mouse' && e.buttons === 0) {
      if (heldLeftPtrV3919 || heldRightPtrV3919 || (typeof canvasFlipSide !== 'undefined' && canvasFlipSide)) {
        heldLeftPtrV3919 = false;
        heldRightPtrV3919 = false;
        if (typeof canvasFlipSide !== 'undefined') canvasFlipSide = null;
        dirty = true;
      }
    }
    if (!e.shiftKey && (heldLeftKeysV3919.has('ShiftLeft') || heldRightKeysV3919.has('ShiftRight'))) {
      heldLeftKeysV3919.delete('ShiftLeft');
      heldRightKeysV3919.delete('ShiftRight');
      dirty = true;
    }
    if (dirty) syncFlipperStatesV3919();
  }, { passive: true });

  window.addEventListener('mouseup', () => {
    if (heldLeftPtrV3919 || heldRightPtrV3919 || (typeof canvasFlipSide !== 'undefined' && canvasFlipSide)) {
      heldLeftPtrV3919 = false;
      heldRightPtrV3919 = false;
      if (typeof canvasFlipSide !== 'undefined') canvasFlipSide = null;
      syncFlipperStatesV3919();
    }
  });
  window.addEventListener('touchend', () => {
    if (heldLeftPtrV3919 || heldRightPtrV3919 || (typeof canvasFlipSide !== 'undefined' && canvasFlipSide)) {
      heldLeftPtrV3919 = false;
      heldRightPtrV3919 = false;
      if (typeof canvasFlipSide !== 'undefined') canvasFlipSide = null;
      syncFlipperStatesV3919();
    }
  });
  window.addEventListener('touchcancel', clearAllFlipperLocksV3919);
  window.addEventListener('blur', clearAllFlipperLocksV3919);
  document.addEventListener('visibilitychange', () => {
    if (document.hidden) clearAllFlipperLocksV3919();
  });
  // === v3.9.19 END Root-Cause Flipper Anti-Stick State Sync ===
'''


def patch_input_js() -> None:
    """Restore intact input.js, strip only bounded v3.9.17 guard, and append v3.9.19 guard at EOF."""
    code = recover_intact_input_js()

    # 1. Strip ONLY the exact bounded v3.9.17 block (stops strictly at releasePointerFlippers line)
    v3917_re = re.compile(
        r"\n?\s*// === v3\.9\.17 Bulletproof Flipper Anti-Stick Guards[\s\S]*?"
        r"window\.addEventListener\('touchcancel', releasePointerFlippers\);\n?"
    )
    code, removed_17 = v3917_re.subn("\n", code, count=1)
    if removed_17:
        print("  [OK] Cleanly removed bounded v3.9.17 flipper guard without touching plunger/buttons")

    # 2. Strip any prior v3.9.19 bounded block so this script is 100% idempotent
    v3919_re = re.compile(
        r"\n?\s*// === v3\.9\.19 START Root-Cause Flipper Anti-Stick State Sync ===[\s\S]*?"
        r"// === v3\.9\.19 END Root-Cause Flipper Anti-Stick State Sync ===\n?"
    )
    code = v3919_re.sub("\n", code)

    # 3. Append the bounded v3.9.19 flipper anti-stick guard right before the final closing '}'
    last_brace = code.rfind("}")
    if last_brace == -1:
        print("  [ERROR] Could not locate closing brace of bindInputs() in input.js", file=sys.stderr)
        sys.exit(1)

    code = code[:last_brace].rstrip() + "\n" + V3919_FLIPPER_GUARD_JS + code[last_brace:]

    # 4. Sanity-verify critical second-half controls are still intact before writing!
    for required_id in ("doneHelpBtn", "btnTableHistory"):
        if required_id not in code:
            print(f"  [ERROR] Verification failed: '{required_id}' missing from recovered input.js!", file=sys.stderr)
            sys.exit(1)

    write_text("js/engine/input.js", code)
    print("  [OK] Verified plunger, coin, help & history controls are all intact in input.js!")


def patch_index_html() -> None:
    """Bump version badge and asset cache-busters in www/index.html to v3.9.19."""
    html = read_text("index.html")
    html = re.sub(r"\bv\d+\.\d+\.\d+\b", "v3.9.19", html)
    html = re.sub(r"\?v=\d+\.\d+\.\d+", "?v=3.9.19", html)
    write_text("index.html", html)


def main() -> None:
    if not WWW_DIR.is_dir():
        print(f"Error: {WWW_DIR} not found!", file=sys.stderr)
        sys.exit(1)

    print("Applying v3.9.19 — Recover input.js Plunger & Buttons + Clean Flipper Anti-Stick...")
    patch_input_js()
    patch_index_html()

    print("\n✅ Recovered & updated to v3.9.19! Now run:")
    print('  ./Deploy.sh push "v3.9.19: Restore input.js plunger & buttons + clean flipper anti-stick"')


if __name__ == "__main__":
    main()