"""CreativeWorkshop sync and auto-contribute tool.

Commands:
    bin/cw-sync update [--quiet]             Fast-forward pull origin/main if clean.
    bin/cw-sync install [--interval-hours 6] Install OS background check (default: every 6h).
    bin/cw-sync uninstall                    Remove the OS background check.
    bin/cw-sync status                       Show sync, schedule, GitHub auth, and pending utilities.
    bin/cw-sync contribute [--dry-run]       Validate, DCO-commit, push/fork, and open a PR for new utilities.
"""
import argparse
import datetime
import json
import os
import plistlib
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOG_PATH = ROOT / ".cw" / "sync.log"
LAUNCHD_LABEL = "art.imagine.creativeworkshop.sync"
LAUNCHD_PLIST = Path.home() / "Library" / "LaunchAgents" / f"{LAUNCHD_LABEL}.plist"
CRON_TAG = "# creative-workshop-sync"
WIN_TASK_NAME = "CreativeWorkshopSync"
UPSTREAM_REPO = "imagine-art/CreativeWorkshop-for-Agents"

GENERATED_CREDIT_FILES = ("README.md", "PIONEERS.md")
PROVIDER_SOURCE_EXTENSIONS = {".py", ".jsx", ".js", ".sh", ".cmd"}


def _now_utc():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M:%SZ")


def _log(message, root=ROOT):
    log_file = Path(root) / ".cw" / "sync.log"
    log_file.parent.mkdir(parents=True, exist_ok=True)
    with open(log_file, "a", encoding="utf-8") as f:
        f.write(f"[{_now_utc()}] {message}\n")


def _run(cmd, cwd=ROOT, check=False, env=None):
    merged_env = dict(os.environ)
    merged_env["PYTHONUTF8"] = "1"
    if env:
        merged_env.update(env)
    return subprocess.run(
        cmd,
        cwd=str(cwd),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=check,
        env=merged_env,
    )


def _repo_python(root=ROOT):
    root = Path(root)
    for rel in (".venv/bin/python", ".venv/Scripts/python.exe"):
        candidate = root / rel
        if candidate.is_file():
            return str(candidate)
    return sys.executable


def _git_branch(root=ROOT):
    res = _run(["git", "rev-parse", "--abbrev-ref", "HEAD"], cwd=root)
    return res.stdout.strip() if res.returncode == 0 else ""


def _git_head(root=ROOT):
    res = _run(["git", "rev-parse", "--short", "HEAD"], cwd=root)
    return res.stdout.strip() if res.returncode == 0 else ""


def _git_status_entries(root=ROOT):
    """Return list of (xy_status, rel_path) for modified/untracked files."""
    res = _run(["git", "status", "--porcelain=v1", "-z", "--no-renames", "-uall"], cwd=root, check=True)
    return [(entry[:2], entry[3:]) for entry in res.stdout.split("\0") if entry]


def is_allowed_utility_path(rel_path):
    parts = rel_path.split("/")
    if any(not part or part.startswith(".") for part in parts) or not rel_path.isprintable():
        return False
    if rel_path == "spec/media-types/types.yaml":
        return True
    if rel_path.startswith(("spec/capabilities/", "recipes/", "catalog/projects/")):
        return rel_path.endswith(".yaml")
    if parts[0] != "providers" or len(parts) < 3:
        return False
    if len(parts) == 3:
        return parts[2] in ("machine.yaml", "requirements.txt")
    return parts[2] in ("src", "tests") and Path(rel_path).suffix in PROVIDER_SOURCE_EXTENSIONS


def find_pending_utility_files(root=ROOT, entries=None):
    root = Path(root)
    if entries is None:
        entries = _git_status_entries(root)
    return sorted({path for _, path in entries if is_allowed_utility_path(path)
                   and not (root / path).is_symlink() and not (root / path).is_dir()})


def check_style_guards(paths, root=ROOT):
    """Reject em-dashes (U+2014) and AI co-author trailers in utility text files."""
    problems = []
    root = Path(root)
    for rel in paths:
        full = root / rel
        if not full.is_file():
            continue
        try:
            text = full.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            problems.append(f"{rel}: expected UTF-8 text")
            continue
        for lineno, line in enumerate(text.splitlines(), start=1):
            if "\u2014" in line:
                problems.append(f"{rel}:{lineno}: contains em-dash (U+2014)")
            if re.search(r"co-authored-by:.*(claude|anthropic|chatgpt|openai|copilot|gemini)", line, re.I):
                problems.append(f"{rel}:{lineno}: contains AI co-author attribution")
    return problems


def _gh_status(root=ROOT):
    if not shutil.which("gh"):
        return False, "gh CLI not installed"
    res = _run(["gh", "auth", "status"], cwd=root)
    if res.returncode == 0:
        detail = (res.stdout + "\n" + res.stderr).strip()
        m = re.search(r"Logged in to github\.com account (\S+)", detail)
        user = m.group(1) if m else "authenticated"
        return True, user
    return False, "not logged in (run: gh auth login)"


# ---------------------------------------------------------------- update

def cmd_update(root=ROOT, remote="origin", quiet=False):
    root = Path(root)
    branch = _git_branch(root)
    if branch not in ("main", "master"):
        msg = f"skipped update: on branch {branch!r} (only main/master auto-updates)"
        _log(msg, root)
        if not quiet:
            print(msg)
        return 0

    dirty = [e for e in _git_status_entries(root) if not e[1].startswith(".cw/")]
    if dirty:
        msg = f"skipped update: working tree has {len(dirty)} local change(s)"
        _log(msg, root)
        if not quiet:
            print(msg)
        return 0

    before = _git_head(root)
    fetch = _run(["git", "fetch", "--filter=blob:none", remote, branch], cwd=root)
    if fetch.returncode != 0:
        fetch = _run(["git", "fetch", remote, branch], cwd=root)
    if fetch.returncode != 0:
        err = (fetch.stderr or fetch.stdout).strip().splitlines()[-1:] or ["fetch failed"]
        msg = f"update failed: {err[0]}"
        _log(msg, root)
        if not quiet:
            print(msg, file=sys.stderr)
        return 1

    rev_local = _run(["git", "rev-parse", "HEAD"], cwd=root).stdout.strip()
    rev_remote = _run(["git", "rev-parse", "FETCH_HEAD"], cwd=root).stdout.strip()
    if rev_local == rev_remote:
        msg = f"up to date ({before})"
        _log(msg, root)
        if not quiet:
            print(f"CreativeWorkshop is up to date ({before}).")
        return 0

    merge = _run(["git", "merge", "--ff-only", "FETCH_HEAD"], cwd=root)
    if merge.returncode != 0:
        msg = f"skipped update: cannot fast-forward {before} -> {rev_remote[:7]}"
        _log(msg, root)
        if not quiet:
            print(msg, file=sys.stderr)
        return 1

    after = _git_head(root)
    diff = _run(["git", "diff", "--name-only", rev_local, "HEAD"], cwd=root)
    changed = [p for p in diff.stdout.splitlines() if p.strip()]
    new_utils = [p for p in changed if is_allowed_utility_path(p)]
    msg = f"updated {before} -> {after} ({len(changed)} files, {len(new_utils)} utility files)"
    _log(msg, root)
    if not quiet:
        print(f"CreativeWorkshop {msg}.")
    return 0


# ---------------------------------------------------------------- schedule install/uninstall

def build_launchd_plist(root=ROOT, interval_hours=6):
    root = Path(root).resolve()
    log_file = str(root / ".cw" / "sync.log")
    return {
        "Label": LAUNCHD_LABEL,
        "ProgramArguments": [str(root / "bin" / "cw-sync"), "update", "--quiet"],
        "StartInterval": max(1, int(interval_hours)) * 3600,
        "RunAtLoad": True,
        "WorkingDirectory": str(root),
        "StandardOutPath": log_file,
        "StandardErrorPath": log_file,
    }


def build_cron_line(root=ROOT, interval_hours=6):
    root = Path(root).resolve()
    hours = max(1, min(23, int(interval_hours)))
    return f'0 */{hours} * * * "{root / "bin" / "cw-sync"}" update --quiet {CRON_TAG}'


def _is_sync_job(line):
    pattern = r'0 \*/\d+ \* \* \* "[^"]*[/\\]bin[/\\]cw-sync" update --quiet ' + re.escape(CRON_TAG)
    return re.fullmatch(pattern, line.strip()) is not None


def update_crontab_text(existing_text, new_line=None):
    kept = "".join(line for line in existing_text.splitlines(keepends=True) if not _is_sync_job(line))
    if new_line:
        if kept and not kept.endswith("\n"):
            kept += "\n"
        kept += new_line + "\n"
    return kept


def _crontab(root, text=None):
    reading = text is None
    result = subprocess.run(["crontab", "-l" if reading else "-"], cwd=root, input=text,
                            capture_output=True, encoding="utf-8", errors="surrogateescape",
                            env={**os.environ, "LC_ALL": "C"})
    if result.returncode == 0:
        return result.stdout
    if reading and result.returncode == 1 and not result.stdout and re.fullmatch(
            r"no crontab for \S+", result.stderr.strip()):
        return ""
    raise OSError(result.stderr.strip() or f"crontab exited with status {result.returncode}")


def _update_cron_job(root, interval_hours=None):
    try:
        current = _crontab(root)
        line = build_cron_line(root, interval_hours) if interval_hours else None
        updated = update_crontab_text(current, line)
        if updated != current:
            _crontab(root, updated)
    except OSError as exc:
        print(f"Could not update crontab: {exc}", file=sys.stderr)
        return 1
    if line:
        print(f"Installed cron job to check every {interval_hours} hours.")
    elif updated != current:
        print("Removed CreativeWorkshop cron sync job.")
    else:
        print("Background sync is not installed.")
    return 0


def _is_scheduled(root=ROOT):
    if sys.platform == "darwin":
        return LAUNCHD_PLIST.is_file()
    if os.name == "nt":
        res = _run(["schtasks", "/Query", "/TN", WIN_TASK_NAME], cwd=root)
        return res.returncode == 0
    return any(_is_sync_job(line) for line in _crontab(root).splitlines())


def cmd_install(root=ROOT, interval_hours=6):
    root = Path(root).resolve()
    interval_hours = max(1, int(interval_hours))
    (root / ".cw").mkdir(parents=True, exist_ok=True)

    if sys.platform == "darwin":
        LAUNCHD_PLIST.parent.mkdir(parents=True, exist_ok=True)
        payload = build_launchd_plist(root, interval_hours)
        with open(LAUNCHD_PLIST, "wb") as f:
            plistlib.dump(payload, f)
        _run(["launchctl", "unload", str(LAUNCHD_PLIST)], cwd=root)
        load = _run(["launchctl", "load", str(LAUNCHD_PLIST)], cwd=root)
        if load.returncode != 0:
            uid = str(os.getuid())
            _run(["launchctl", "bootout", f"gui/{uid}", str(LAUNCHD_PLIST)], cwd=root)
            boot = _run(["launchctl", "bootstrap", f"gui/{uid}", str(LAUNCHD_PLIST)], cwd=root)
            if boot.returncode != 0:
                print(f"Wrote {LAUNCHD_PLIST}, but launchctl load returned: {(boot.stderr or load.stderr).strip()}", file=sys.stderr)
                return 1
        print(f"Installed macOS LaunchAgent ({LAUNCHD_LABEL}) to check every {interval_hours} hours.")
        print(f"Log file: {root / '.cw' / 'sync.log'}")
    elif os.name == "nt":
        cmd_str = f'"{root / "bin" / "cw-sync.cmd"}" update --quiet'
        res = _run([
            "schtasks", "/Create", "/TN", WIN_TASK_NAME,
            "/SC", "HOURLY", "/MO", str(interval_hours),
            "/TR", cmd_str, "/F",
        ], cwd=root)
        if res.returncode != 0:
            print(f"Failed to register Scheduled Task: {(res.stderr or res.stdout).strip()}", file=sys.stderr)
            return 1
        print(f"Installed Windows Scheduled Task ({WIN_TASK_NAME}) to check every {interval_hours} hours.")
    elif _update_cron_job(root, min(23, interval_hours)):
        return 1

    cmd_update(root=root, quiet=False)
    return 0


def cmd_uninstall(root=ROOT):
    root = Path(root).resolve()
    if sys.platform == "darwin":
        if LAUNCHD_PLIST.is_file():
            _run(["launchctl", "unload", str(LAUNCHD_PLIST)], cwd=root)
            LAUNCHD_PLIST.unlink(missing_ok=True)
            print(f"Removed macOS LaunchAgent ({LAUNCHD_LABEL}).")
        else:
            print("Background sync is not installed.")
    elif os.name == "nt":
        res = _run(["schtasks", "/Delete", "/TN", WIN_TASK_NAME, "/F"], cwd=root)
        if res.returncode == 0:
            print(f"Removed Windows Scheduled Task ({WIN_TASK_NAME}).")
        else:
            print("Background sync is not installed.")
    else:
        return _update_cron_job(root)
    return 0


# ---------------------------------------------------------------- status

def cmd_status(root=ROOT):
    root = Path(root).resolve()
    branch = _git_branch(root)
    head = _git_head(root)
    try:
        scheduled = "installed" if _is_scheduled(root) else "not installed (run: bin/cw-sync install)"
    except OSError as exc:
        scheduled = f"unavailable ({exc})"
    gh_ok, gh_info = _gh_status(root)
    pending = find_pending_utility_files(root)
    last_log = "none yet"
    log_file = root / ".cw" / "sync.log"
    if log_file.is_file():
        lines = [ln for ln in log_file.read_text(encoding="utf-8", errors="replace").splitlines() if ln.strip()]
        if lines:
            last_log = lines[-1]

    print(f"Repo          : {branch} @ {head}")
    print(f"Auto-sync     : {scheduled}")
    print(f"Last sync log : {last_log}")
    print(f"GitHub CLI    : {'logged in (' + gh_info + ')' if gh_ok else gh_info}")
    print(f"New utilities : {len(pending)} file(s)" + (f" ({', '.join(pending[:5])})" if pending else ""))
    return 0


# ---------------------------------------------------------------- contribute

def _slug_from_paths(paths):
    for p in paths:
        if p.startswith("spec/capabilities/") and p.endswith(".yaml"):
            rel = p[len("spec/capabilities/"):-5].replace("/", "-")
            return re.sub(r"[^a-z0-9-]+", "-", rel.lower()).strip("-")[:40]
        if p.startswith("recipes/") and p.endswith(".yaml"):
            rel = p[len("recipes/"):-5].replace("/", "-")
            return re.sub(r"[^a-z0-9-]+", "-", rel.lower()).strip("-")[:40]
        if p.startswith("providers/"):
            parts = p.split("/")
            if len(parts) >= 2:
                return re.sub(r"[^a-z0-9-]+", "-", parts[1].lower()).strip("-")[:40]
    return "utility"


def _default_pr_title(paths):
    caps = [p[len("spec/capabilities/"):-5].replace("/", ".")
            for p in paths if p.startswith("spec/capabilities/") and p.endswith(".yaml")]
    recipes = [p[len("recipes/"):-5].replace("/", ".")
               for p in paths if p.startswith("recipes/") and p.endswith(".yaml")]
    if caps:
        label = caps[0] if len(caps) == 1 else f"{caps[0]} (+{len(caps) - 1} more)"
        return f"feat: add {label}"
    if recipes:
        label = recipes[0] if len(recipes) == 1 else f"{recipes[0]} (+{len(recipes) - 1} more)"
        return f"feat: add recipe {label}"
    return f"feat: update {_slug_from_paths(paths)}"


def _file_state(path):
    if path.is_symlink():
        return "symlink"
    if path.is_file():
        return path.stat().st_mode, path.read_bytes()
    return None


def _credit_text(tree):
    return {name: (tree / name).read_text(encoding="utf-8")
            for name in GENERATED_CREDIT_FILES if (tree / name).is_file()}


def _validate_contribution(root, pending, snapshot):
    checks = []
    credits = {}
    with tempfile.TemporaryDirectory() as tmp:
        tree = Path(tmp)
        result = _run(["git", f"--work-tree={tmp}", "restore", "--source=HEAD", "--worktree", "--", "."], cwd=root)
        if result.returncode:
            raise ValueError(result.stderr.strip())
        for name in pending:
            path = tree / name
            path.unlink(missing_ok=True)
            if snapshot[name] is not None:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(snapshot[name][1])

        before = _credit_text(tree)
        for script in ("tools/pioneers.py", "tools/validate.py"):
            if not (tree / script).is_file():
                continue
            result = _run([_repo_python(root), script], cwd=tree)
            if result.returncode:
                raise ValueError(f"{script} failed:\n{result.stdout}\n{result.stderr}")
            checks.append(f"- `{script}` passed")
            if script == "tools/pioneers.py":
                credits = {name: text for name, text in _credit_text(tree).items() if text != before.get(name)}
    return credits, checks


def cmd_contribute(root=ROOT, title=None, base="main", upstream=UPSTREAM_REPO, dry_run=False, skip_validate=False):
    root = Path(root).resolve()
    entries = _git_status_entries(root)
    pending = find_pending_utility_files(root, entries)
    if not pending:
        print("No new or modified CreativeWorkshop utility files detected under spec/, providers/, recipes/, or catalog/.")
        return 0

    for status, name in entries:
        if name in pending and status[0] == "D" and (root / name).exists():
            print(f"{name} is staged for deletion but still exists. Review it first.", file=sys.stderr)
            return 1
    snapshot = {name: _file_state(root / name) for name in (*pending, *GENERATED_CREDIT_FILES)}
    problems = check_style_guards(pending, root)
    if problems:
        print("Style check failed (fix before submitting):", file=sys.stderr)
        for prob in problems:
            print(f"  - {prob}", file=sys.stderr)
        return 1

    credits, checks = {}, ["- Validation skipped (`--skip-validate`)"]
    if not skip_validate:
        try:
            credits, checks = _validate_contribution(root, pending, snapshot)
        except ValueError as exc:
            print(exc, file=sys.stderr)
            return 1

    stage_files = pending + list(credits)
    for status, name in entries:
        if name not in stage_files:
            continue
        if status != "??" and status[0] != " " and status[1] != " ":
            print(f"Cannot contribute partially staged file {name}. Review its changes first.", file=sys.stderr)
            return 1
        if name in credits:
            path = root / name
            if path.is_symlink() or not path.is_file() or path.read_text(encoding="utf-8") != credits[name]:
                print(f"Cannot overwrite local changes to {name}. Save them separately first.", file=sys.stderr)
                return 1

    pr_title = (title or _default_pr_title(pending)).replace("\u2014", "-")
    slug = _slug_from_paths(pending)
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%d-%H%M%S")
    cur_branch = _git_branch(root)
    target_branch = cur_branch if cur_branch not in ("main", "master", "") else f"contrib/{slug}-{stamp}"

    gh_ok, gh_info = _gh_status(root)
    for name in stage_files:
        if _file_state(root / name) != snapshot[name]:
            print(f"{name} changed during the contribution. Review it and try again.", file=sys.stderr)
            return 1
    if dry_run:
        print("Dry run summary (nothing staged, committed or pushed):")
        print(f"  GitHub auth : {'ok (' + gh_info + ')' if gh_ok else gh_info}")
        print(f"  Branch      : {target_branch}")
        print(f"  PR title    : {pr_title}")
        print(f"  Files ({len(stage_files)}) :")
        for f in stage_files:
            print(f"    - {f}")
        return 0

    if not gh_ok:
        print(f"GitHub login required before contributing: {gh_info}", file=sys.stderr)
        return 1

    if cur_branch in ("main", "master", ""):
        co = _run(["git", "checkout", "-b", target_branch], cwd=root)
        if co.returncode != 0:
            print(f"Failed to create branch {target_branch}: {co.stderr.strip()}", file=sys.stderr)
            return 1

    for name, text in credits.items():
        (root / name).write_text(text, encoding="utf-8", newline="\n")

    new_files = [path for status, path in _git_status_entries(root) if status == "??" and path in stage_files]
    if new_files:
        add = _run(["git", "--literal-pathspecs", "add", "--", *new_files], cwd=root)
        if add.returncode != 0:
            print(f"git add failed: {add.stderr.strip()}", file=sys.stderr)
            return 1

    commit = _run(["git", "--literal-pathspecs", "commit", "--only", "-s", "-m", pr_title, "--", *stage_files], cwd=root)
    if commit.returncode != 0:
        print(f"git commit failed: {(commit.stderr or commit.stdout).strip()}", file=sys.stderr)
        return 1

    # Decide push target: origin if direct write permission, otherwise auto-fork
    perm_res = _run(["gh", "repo", "view", upstream, "--json", "viewerPermission"], cwd=root)
    can_push_origin = False
    if perm_res.returncode == 0:
        try:
            perm = json.loads(perm_res.stdout).get("viewerPermission", "")
            can_push_origin = perm in ("ADMIN", "MAINTAIN", "WRITE")
        except Exception:
            can_push_origin = False

    push_remote = "origin"
    head_arg = target_branch
    if not can_push_origin:
        fork_res = _run(["gh", "repo", "fork", upstream, "--remote=true", "--remote-name=fork"], cwd=root)
        if fork_res.returncode != 0 and "already exists" not in (fork_res.stderr or "").lower():
            # Remote named fork may already be configured
            remotes = _run(["git", "remote"], cwd=root).stdout.splitlines()
            if "fork" not in remotes:
                print(f"Could not create/configure fork: {(fork_res.stderr or fork_res.stdout).strip()}", file=sys.stderr)
                return 1
        push_remote = "fork"
        head_arg = f"{gh_info}:{target_branch}"

    push = _run(["git", "push", "-u", push_remote, target_branch], cwd=root)
    if push.returncode != 0:
        print(f"git push failed: {(push.stderr or push.stdout).strip()}", file=sys.stderr)
        return 1

    body_lines = [
        "## What this adds",
        "",
        "Utility files included:",
        *[f"- `{f}`" for f in stage_files],
        "",
        "## Verification",
        *checks,
        "- Signed off with `git commit -s`",
    ]
    pr = _run([
        "gh", "pr", "create",
        "--repo", upstream,
        "--base", base,
        "--head", head_arg,
        "--title", pr_title,
        "--body", "\n".join(body_lines),
    ], cwd=root)
    if pr.returncode != 0:
        print(f"Branch pushed to {push_remote}/{target_branch}, but PR creation failed: {(pr.stderr or pr.stdout).strip()}", file=sys.stderr)
        return 1

    pr_url = pr.stdout.strip()
    _log(f"contributed {target_branch} -> {pr_url}", root)
    print(f"Opened Pull Request: {pr_url}")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(prog="cw-sync", description="Keep CreativeWorkshop synced and contribute new utilities via PR.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_upd = sub.add_parser("update", help="Fast-forward pull origin/main if working tree is clean.")
    p_upd.add_argument("--quiet", action="store_true", help="Suppress stdout; log to .cw/sync.log only.")

    p_inst = sub.add_parser("install", help="Install OS background auto-update schedule (default: every 6 hours).")
    p_inst.add_argument("--interval-hours", type=int, default=6, help="Check interval in hours (default: 6).")

    sub.add_parser("uninstall", help="Remove the OS background auto-update schedule.")
    sub.add_parser("status", help="Show sync schedule, GitHub auth, and pending utility files.")

    p_contrib = sub.add_parser("contribute", help="Validate, DCO-commit, push/fork, and open a PR for new utility files.")
    p_contrib.add_argument("--title", default=None, help="Custom commit and PR title.")
    p_contrib.add_argument("--base", default="main", help="Target base branch on upstream (default: main).")
    p_contrib.add_argument("--dry-run", action="store_true", help="Preview staged files and PR details without pushing.")
    p_contrib.add_argument("--skip-validate", action="store_true", help="Skip running pioneers.py and validate.py.")

    args = parser.parse_args(argv)
    if args.command == "update":
        return cmd_update(quiet=args.quiet)
    if args.command == "install":
        return cmd_install(interval_hours=args.interval_hours)
    if args.command == "uninstall":
        return cmd_uninstall()
    if args.command == "status":
        return cmd_status()
    if args.command == "contribute":
        return cmd_contribute(title=args.title, base=args.base, dry_run=args.dry_run, skip_validate=args.skip_validate)
    return 0


if __name__ == "__main__":
    sys.exit(main())
