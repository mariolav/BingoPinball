#!/usr/bin/env python3
"""
BingoPinball Git & Docker Redeploy Helper for TNAS.

Usage:
  ./Deploy.sh init                             Initialize git repo in SRC_DIR if needed
  ./Deploy.sh push ["commit message"]          Stage, commit, rebase with origin/main (if exists), and push
  ./Deploy.sh sync-push ["commit message"]     Same as push
  ./Deploy.sh force-push ["commit message"]    Stage, commit, and push with --force-with-lease
  ./Deploy.sh raw-push ["commit message"]      Stage, commit, and push without pulling first
  ./Deploy.sh redeploy                         Sync www/ & Docker files to DOCKER_DIR and rebuild container
  ./Deploy.sh pull-redeploy                    Pull latest from GitHub into SRC_DIR, then redeploy
  ./Deploy.sh write-workflow                   Write .github/workflows/docker-publish.yml for GHCR
  ./Deploy.sh ensure-docker-files              Create Dockerfile & docker-compose.yml in SRC_DIR if missing
"""

import os
import shutil
import subprocess
import sys
from pathlib import Path

# =============================================================================
# PROJECT CONFIGURATION
# =============================================================================
SRC_DIR = Path("/Volume1/MNPpc/BingoPinball")
DOCKER_DIR = Path("/Volume1/public/docker/bingo-pinball")
GITHUB_USER = os.environ.get("GITHUB_USER", "mariolav").strip()
REPO_NAME = "BingoPinball"
REPO_URL_BASE = f"https://github.com/{GITHUB_USER}/{REPO_NAME}.git"
BRANCH = "main"

# Reuse your existing ~/.rou_github_token automatically, or a dedicated ~/.bingo_github_token
TOKEN_FILES = [
    Path.home() / ".bingo_github_token",
    Path.home() / ".rou_github_token",
]

TOKEN_PLACEHOLDER = "PASTE_YOUR_GITHUB_TOKEN_HERE"
GITHUB_TOKEN = os.environ.get("GITHUB_TOKEN", "").strip()
if not GITHUB_TOKEN and TOKEN_PLACEHOLDER != "PASTE_YOUR_GITHUB_TOKEN_HERE":
    GITHUB_TOKEN = TOKEN_PLACEHOLDER.strip()
if not GITHUB_TOKEN:
    for token_path in TOKEN_FILES:
        if token_path.is_file():
            token_val = token_path.read_text(encoding="utf-8").strip()
            if token_val:
                GITHUB_TOKEN = token_val
                break

# Files and directories synced from SRC_DIR -> DOCKER_DIR during redeploy
DEPLOY_FILES = [
    "Dockerfile",
    "docker-compose.yml",
]

DEPLOY_DIRS = [
    "www",
]


# =============================================================================
# CORE HELPERS
# =============================================================================
def run(cmd, cwd=None, check=True, quiet=False):
    """Run a shell command and stream or capture output (masking any GitHub token)."""
    display = " ".join(str(c) for c in cmd)
    if GITHUB_TOKEN:
        display = display.replace(GITHUB_TOKEN, "****")
    if not quiet:
        print(f"$ {display}")
    res = subprocess.run(
        cmd,
        cwd=str(cwd) if cwd else None,
        text=True,
        capture_output=quiet,
    )
    if check and res.returncode != 0:
        raise subprocess.CalledProcessError(res.returncode, cmd, res.stdout, res.stderr)
    return res


def check_dir(path: Path):
    """Ensure a required directory exists."""
    if not path.is_dir():
        print(f"Error: Directory not found: {path}", file=sys.stderr)
        sys.exit(1)


def get_auth_repo_url() -> str:
    """Return authenticated GitHub URL if a token is available."""
    if GITHUB_TOKEN:
        return f"https://{GITHUB_USER}:{GITHUB_TOKEN}@github.com/{GITHUB_USER}/{REPO_NAME}.git"
    return REPO_URL_BASE


def run_git(args, cwd=SRC_DIR, check=True, quiet=False):
    """Execute a git command using alpine/git in Docker."""
    cmd = [
        "docker",
        "run",
        "--rm",
        "-i",
        "-v",
        f"{cwd}:/git",
        "-w",
        "/git",
        "alpine/git",
        "-c",
        "safe.directory=/git",
        *args,
    ]
    return run(cmd, check=check, quiet=quiet)


def ensure_git_identity():
    """Set a local git user name and email if missing."""
    name_res = run_git(["config", "user.name"], check=False, quiet=True)
    if name_res.returncode != 0 or not name_res.stdout.strip():
        run_git(["config", "user.name", GITHUB_USER or "mariolav"], quiet=True)

    email_res = run_git(["config", "user.email"], check=False, quiet=True)
    if email_res.returncode != 0 or not email_res.stdout.strip():
        run_git(
            ["config", "user.email", f"{GITHUB_USER or 'mariolav'}@users.noreply.github.com"],
            quiet=True,
        )


def ensure_gitignore():
    """Keep backup files, OS junk, and Tauri/Android build artifacts out of Git."""
    gitignore_path = SRC_DIR / ".gitignore"
    ignore_entries = [
        "* old",
        "*.bak",
        "*.swp",
        ".DS_Store",
        "Thumbs.db",
        "desktop.ini",
        "node_modules/",
        "*.log",
        "src-tauri/target/",
        "src-tauri/gen/android/app/build/",
        "src-tauri/gen/android/.gradle/",
        "src-tauri/gen/android/local.properties",
        "*.keystore",
        "*.jks",
        "key.properties",
    ]
    existing = gitignore_path.read_text(encoding="utf-8") if gitignore_path.is_file() else ""
    lines = existing.splitlines()
    added = False
    for entry in ignore_entries:
        if entry not in lines:
            lines.append(entry)
            added = True
    if added or not gitignore_path.is_file():
        gitignore_path.write_text("\n".join(lines).strip() + "\n", encoding="utf-8", newline="\n")


def ensure_branch_main():
    """Ensure current branch is main so GitHub Actions triggers consistently."""
    run_git(["checkout", "-B", BRANCH], quiet=True)


def remote_branch_exists() -> bool:
    """Return True if origin already has the target branch (handles brand-new empty repos)."""
    res = run_git(
        ["ls-remote", "--heads", get_auth_repo_url(), BRANCH],
        check=False,
        quiet=True,
    )
    return res.returncode == 0 and bool(res.stdout.strip())


# =============================================================================
# COMMANDS
# =============================================================================
def cmd_ensure_docker_files():
    """Create Dockerfile and docker-compose.yml in SRC_DIR if missing."""
    check_dir(SRC_DIR)

    dockerfile_path = SRC_DIR / "Dockerfile"
    if not dockerfile_path.is_file():
        dockerfile_path.write_text(
            "FROM nginx:alpine\n"
            "\n"
            "COPY www/ /usr/share/nginx/html/\n"
            "RUN chmod -R a+rX /usr/share/nginx/html\n",
            encoding="utf-8",
            newline="\n",
        )
        print(f"==> Created {dockerfile_path}")

    compose_path = SRC_DIR / "docker-compose.yml"
    if not compose_path.is_file():
        compose_path.write_text(
            "services:\n"
            "  bingo-pinball:\n"
            "    build:\n"
            "      context: .\n"
            "      dockerfile: Dockerfile\n"
            "    container_name: bally-magic-lines-bingo\n"
            "    restart: unless-stopped\n"
            "    ports:\n"
            '      - "8190:80"\n',
            encoding="utf-8",
            newline="\n",
        )
        print(f"==> Created {compose_path}")


def cmd_init():
    """Initialize git repository in SRC_DIR."""
    check_dir(SRC_DIR)
    cmd_ensure_docker_files()
    ensure_gitignore()

    if (SRC_DIR / ".git").is_dir():
        print(f"Git repository already exists in {SRC_DIR}")
    else:
        run_git(["init", "-b", BRANCH])
        run_git(["remote", "add", "origin", REPO_URL_BASE], check=False)

    ensure_git_identity()
    print(f"==> Ready! Create an empty repo named '{REPO_NAME}' on GitHub, then run:")
    print('    ./Deploy.sh push "Initial commit: Bally 1955 Magic Lines Bingo Pinball"')


def cmd_push(msg: str, sync_first: bool = True, force_lease: bool = False):
    """Stage changes, commit if needed, optionally rebase from origin/main, and push."""
    check_dir(SRC_DIR)
    if not (SRC_DIR / ".git").is_dir():
        print(f"Error: Git is not initialized in {SRC_DIR}. Run './Deploy.sh init' first.", file=sys.stderr)
        sys.exit(1)

    ensure_git_identity()
    ensure_gitignore()
    ensure_branch_main()

    print(f"==> Staging and committing changes in {SRC_DIR}...")
    run_git(["add", "."])

    diff = run_git(["diff", "--cached", "--quiet"], check=False, quiet=True)
    if diff.returncode == 0:
        print("No new file changes to commit.")
    else:
        run_git(["commit", "-m", msg])

    if sync_first and not force_lease:
        if remote_branch_exists():
            print(f"==> Pulling and rebasing latest changes from origin/{BRANCH}...")
            run_git(["pull", "--rebase", get_auth_repo_url(), BRANCH])
        else:
            print(f"==> Remote branch '{BRANCH}' does not exist yet (first push) — skipping pull.")

    print(f"==> Pushing branch '{BRANCH}' to {REPO_URL_BASE}...")
    push_args = ["push"]
    if force_lease:
        push_args.append("--force-with-lease")
    push_args.extend([get_auth_repo_url(), f"HEAD:refs/heads/{BRANCH}"])
    run_git(push_args)
    run_git(["log", "-1", "--oneline"])
    print("==> GitHub push completed!")


def cmd_redeploy():
    """Sync files to DOCKER_DIR and rebuild/restart the Docker Compose stack."""
    check_dir(SRC_DIR)
    DOCKER_DIR.mkdir(parents=True, exist_ok=True)
    cmd_ensure_docker_files()

    print(f"==> Syncing updated files from {SRC_DIR} -> {DOCKER_DIR}...")
    for filename in DEPLOY_FILES:
        src_file = SRC_DIR / filename
        dst_file = DOCKER_DIR / filename
        if src_file.is_file():
            shutil.copy2(src_file, dst_file)
            print(f"    Copied {filename}")
        else:
            print(f"Warning: {src_file} not found, skipping.", file=sys.stderr)

    for dirname in DEPLOY_DIRS:
        src_dir = SRC_DIR / dirname
        dst_dir = DOCKER_DIR / dirname
        if src_dir.is_dir():
            if dst_dir.exists():
                shutil.rmtree(dst_dir)
            shutil.copytree(src_dir, dst_dir)
            print(f"    Synced {dirname}/")
        else:
            print(f"Warning: {src_dir} not found, skipping.", file=sys.stderr)

    print("==> Rebuilding and restarting BingoPinball container (port 8190)...")
    compose_cmd = ["docker", "compose"]
    if shutil.which("docker-compose") and subprocess.run(
        ["docker", "compose", "version"], capture_output=True
    ).returncode != 0:
        compose_cmd = ["docker-compose"]

    run([*compose_cmd, "up", "-d", "--build"], cwd=DOCKER_DIR)
    print("==> Redeploy complete! Open http://192.168.1.12:8190")


def cmd_pull_redeploy():
    """Pull latest changes from GitHub into SRC_DIR and redeploy."""
    check_dir(SRC_DIR)
    ensure_git_identity()
    print(f"==> Pulling latest changes from origin/{BRANCH} into {SRC_DIR}...")
    run_git(["pull", "--rebase", get_auth_repo_url(), BRANCH])
    cmd_redeploy()


def cmd_write_workflow():
    """Write .github/workflows/docker-publish.yml with exact 2-space YAML indentation."""
    check_dir(SRC_DIR)
    image_name = f"ghcr.io/{GITHUB_USER.lower()}/bingo-pinball:latest"
    workflow_content = (
        "name: Build and Push BingoPinball to GHCR\n"
        "\n"
        "on:\n"
        "  push:\n"
        '    branches: ["main"]\n'
        "  workflow_dispatch:\n"
        "\n"
        "permissions:\n"
        "  contents: read\n"
        "  packages: write\n"
        "\n"
        "jobs:\n"
        "  build-and-push:\n"
        "    runs-on: ubuntu-latest\n"
        "    steps:\n"
        "      - name: Checkout repository\n"
        "        uses: actions/checkout@v4\n"
        "\n"
        "      - name: Log in to GitHub Container Registry\n"
        "        uses: docker/login-action@v3\n"
        "        with:\n"
        "          registry: ghcr.io\n"
        "          username: ${{ github.actor }}\n"
        "          password: ${{ secrets.GITHUB_TOKEN }}\n"
        "\n"
        "      - name: Build and push Docker image\n"
        "        uses: docker/build-push-action@v6\n"
        "        with:\n"
        "          context: .\n"
        "          push: true\n"
        f"          tags: {image_name}\n"
    )
    workflow_path = SRC_DIR / ".github" / "workflows" / "docker-publish.yml"
    workflow_path.parent.mkdir(parents=True, exist_ok=True)
    workflow_path.write_text(workflow_content, encoding="utf-8", newline="\n")
    print(f"==> Wrote clean workflow file to {workflow_path}")


def main():
    action = sys.argv[1] if len(sys.argv) > 1 else ""
    msg = sys.argv[2] if len(sys.argv) > 2 else "Update BingoPinball"

    if action == "init":
        cmd_init()
    elif action == "push":
        cmd_push(msg, sync_first=True)
    elif action == "sync-push":
        cmd_push(msg, sync_first=True)
    elif action == "force-push":
        cmd_push(msg, sync_first=False, force_lease=True)
    elif action == "raw-push":
        cmd_push(msg, sync_first=False)
    elif action == "redeploy":
        cmd_redeploy()
    elif action == "pull-redeploy":
        cmd_pull_redeploy()
    elif action == "write-workflow":
        cmd_write_workflow()
    elif action == "ensure-docker-files":
        cmd_ensure_docker_files()
    else:
        print(__doc__.strip())
        sys.exit(1)


if __name__ == "__main__":
    main()