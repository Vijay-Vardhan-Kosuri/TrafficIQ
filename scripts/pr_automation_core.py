"""Shared PR automation engine for Developer 1 and Developer 2."""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request

from pr_manifest import PRSpec, get_prs_for_developer

REPO_ROOT = Path(__file__).resolve().parent.parent


def run_git(args: list[str], env: dict | None = None, check: bool = True) -> subprocess.CompletedProcess:
    merged_env = os.environ.copy()
    if env:
        merged_env.update(env)
    return subprocess.run(
        ["git", *args],
        cwd=str(REPO_ROOT),
        env=merged_env,
        text=True,
        capture_output=True,
        check=check,
    )


def parse_github_repo(explicit_repo: str | None = None) -> str:
    if explicit_repo:
        return explicit_repo.strip()
    env_repo = os.environ.get("GITHUB_REPO", "").strip()
    if env_repo:
        return env_repo
    res = run_git(["remote", "get-url", "origin"], check=False)
    url = res.stdout.strip()
    if not url:
        raise RuntimeError(
            "No 'origin' git remote found. Set one with `git remote add origin https://github.com/<owner>/<repo>.git` or pass --repo owner/repo."
        )
    # Handle https://github.com/owner/repo.git or git@github.com:owner/repo.git
    match = re.search(r"github\.com[:/]([^/]+/[^/.]+?)(?:\.git)?$", url)
    if not match:
        raise RuntimeError(f"Could not parse GitHub owner/repo from origin URL: {url}")
    return match.group(1)


def github_api(
    method: str,
    endpoint: str,
    token: str,
    payload: dict | None = None,
) -> tuple[int, dict]:
    url = f"https://api.github.com{endpoint}"
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "TrafficIQ-PR-Automation",
    }
    if data is not None:
        headers["Content-Type"] = "application/json"

    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            raw = resp.read().decode("utf-8")
            return resp.status, json.loads(raw) if raw else {}
    except urllib.error.HTTPError as exc:
        raw = exc.read().decode("utf-8", errors="replace")
        try:
            parsed = json.loads(raw)
        except json.JSONDecodeError:
            parsed = {"message": raw}
        return exc.code, parsed


def git_push_with_token(branch: str, token: str) -> None:
    """Push a branch using an ephemeral GIT_ASKPASS helper so the PAT is never logged or saved."""
    with tempfile.NamedTemporaryFile("w", suffix=".bat", delete=False, encoding="utf-8") as askpass:
        askpass.write("@echo off\n")
        askpass.write('echo %* | findstr /i "Username" >nul && (echo x-access-token) || (echo %TIQ_GH_PAT%)\n')
        askpass_path = askpass.name

    try:
        env = {
            "GIT_TERMINAL_PROMPT": "0",
            "GIT_ASKPASS": askpass_path,
            "TIQ_GH_PAT": token,
        }
        proc = run_git(["push", "-u", "origin", branch], env=env, check=False)
        if proc.returncode != 0:
            raise RuntimeError(f"git push failed for {branch}: {proc.stderr.strip()}")
    finally:
        try:
            os.unlink(askpass_path)
        except OSError:
            pass


def ensure_base_branch_synced(base: str, do_push: bool, token: str | None) -> None:
    cur = run_git(["rev-parse", "--abbrev-ref", "HEAD"], check=False).stdout.strip()
    if cur != base:
        run_git(["checkout", base], check=True)
    if do_push and token:
        with tempfile.NamedTemporaryFile("w", suffix=".bat", delete=False, encoding="utf-8") as askpass:
            askpass.write("@echo off\n")
            askpass.write('echo %* | findstr /i "Username" >nul && (echo x-access-token) || (echo %TIQ_GH_PAT%)\n')
            askpass_path = askpass.name
        try:
            env = {"GIT_TERMINAL_PROMPT": "0", "GIT_ASKPASS": askpass_path, "TIQ_GH_PAT": token}
            run_git(["pull", "--ff-only", "origin", base], env=env, check=False)
        finally:
            try:
                os.unlink(askpass_path)
            except OSError:
                pass


def find_existing_pr(repo: str, head_branch: str, token: str) -> dict | None:
    owner = repo.split("/")[0]
    code, data = github_api("GET", f"/repos/{repo}/pulls?state=all&head={owner}:{head_branch}", token)
    if code == 200 and isinstance(data, list) and data:
        return data[0]
    return None


def create_and_maybe_merge_pr(
    pr: PRSpec,
    repo: str,
    base: str,
    token: str,
    do_merge: bool,
    no_wait: bool,
    merge_method: str,
) -> None:
    existing = find_existing_pr(repo, pr.branch_name, token)
    if existing:
        pr_number = existing["number"]
        state = existing.get("state")
        merged = existing.get("merged_at") is not None
        print(f"  [PR #{pr.code}] Existing GitHub PR #{pr_number} (state={state}, merged={merged})")
        if merged or not do_merge:
            return
    else:
        body = (
            f"### {pr.phase}\n\n"
            f"- **PR:** {pr.code}\n"
            f"- **Commit:** `{pr.commit_message}`\n"
            f"- **Base Branch:** `{base}`\n"
        )
        code, resp = github_api(
            "POST",
            f"/repos/{repo}/pulls",
            token,
            payload={"title": pr.title, "head": pr.branch_name, "base": base, "body": body},
        )
        if code not in (200, 201):
            raise RuntimeError(f"Failed to create PR #{pr.code} ({code}): {resp.get('message', resp)}")
        pr_number = resp["number"]
        print(f"  [PR #{pr.code}] Opened GitHub PR #{pr_number}: {pr.title}")

    if do_merge:
        if not no_wait:
            time.sleep(2.0)
        attempts = 1 if no_wait else 5
        for attempt in range(attempts):
            m_code, m_resp = github_api(
                "PUT",
                f"/repos/{repo}/pulls/{pr_number}/merge",
                token,
                payload={"merge_method": merge_method, "commit_title": f"{pr.title} (#{pr_number})"},
            )
            if m_code in (200, 201):
                print(f"  [PR #{pr.code}] Merged PR #{pr_number} into {base}")
                github_api("DELETE", f"/repos/{repo}/git/refs/heads/{pr.branch_name}", token)
                return
            if m_code in (405, 409) and attempt < attempts - 1:
                time.sleep(2.0)
                continue
            raise RuntimeError(f"Failed to merge PR #{pr_number} ({m_code}): {m_resp.get('message', m_resp)}")


def run_pr_automation(
    developer: int,
    name_env: str,
    email_env: str,
    token_env: str,
    argv: list[str] | None = None,
) -> int:
    parser = argparse.ArgumentParser(description=f"TrafficIQ Developer {developer} PR Automation")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("list", help="List assigned PRs for this developer")

    run_p = sub.add_parser("run-all", help="Create branches, commit, push, open PRs, and optionally merge")
    run_p.add_argument("--push", action="store_true", help="Push feature branches and open GitHub PRs")
    run_p.add_argument("--merge", action="store_true", help="Merge opened PRs into base branch")
    run_p.add_argument("--allow-empty", action="store_true", help="Allow empty commits when mapped files have no diff")
    run_p.add_argument("--no-wait", action="store_true", help="Merge immediately without waiting for checks")
    run_p.add_argument("--base", default="main", help="Permanent base branch (default: main)")
    run_p.add_argument("--repo", default="", help="GitHub repository in owner/repo format")
    run_p.add_argument("--merge-method", default="squash", choices=["merge", "squash", "rebase"])
    run_p.add_argument("--start", type=int, default=1, help="Start PR number (inclusive)")
    run_p.add_argument("--end", type=int, default=120, help="End PR number (inclusive)")
    run_p.add_argument("--only-pr", type=int, default=None, help="Run a single PR number")
    run_p.add_argument("--dry-run", action="store_true", help="Print actions without modifying git or GitHub")

    args = parser.parse_args(argv)
    prs = get_prs_for_developer(developer)

    if args.command == "list":
        for pr in prs:
            print(f"PR {pr.code} | {pr.branch_name} | {pr.title} | {pr.commit_message}")
        print(f"Total assigned PRs for Developer {developer}: {len(prs)}")
        return 0

    git_name = os.environ.get(name_env, "").strip()
    git_email = os.environ.get(email_env, "").strip()
    token = os.environ.get(token_env, "").strip()

    if not git_name or not git_email:
        print(f"Error: {name_env} and {email_env} environment variables must be set.", file=sys.stderr)
        return 1
    if (args.push or args.merge) and not token and not args.dry_run:
        print(f"Error: {token_env} environment variable must be set for --push/--merge.", file=sys.stderr)
        return 1

    repo = parse_github_repo(args.repo or None) if (args.push or args.merge) and not args.dry_run else (args.repo or "owner/TrafficIQ")

    selected = [
        pr
        for pr in prs
        if (args.only_pr is not None and pr.number == args.only_pr)
        or (args.only_pr is None and args.start <= pr.number <= args.end)
    ]

    print(f"Developer {developer}: {git_name} <{git_email}> | PRs to process: {len(selected)}")

    author_env = {
        "GIT_AUTHOR_NAME": git_name,
        "GIT_AUTHOR_EMAIL": git_email,
        "GIT_COMMITTER_NAME": git_name,
        "GIT_COMMITTER_EMAIL": git_email,
    }

    for pr in selected:
        print(f"\n==> PR {pr.code}: {pr.title}")
        if args.dry_run:
            print(f"  [dry-run] branch={pr.branch_name}, commit='{pr.commit_message}', push={args.push}, merge={args.merge}")
            continue

        ensure_base_branch_synced(args.base, args.push, token)
        branch_exists = run_git(["rev-parse", "--verify", pr.branch_name], check=False).returncode == 0
        if branch_exists:
            run_git(["checkout", pr.branch_name], check=True)
        else:
            run_git(["checkout", "-b", pr.branch_name], check=True)

        # Stage mapped paths that exist in the workspace
        existing_paths = [p for p in pr.paths if (REPO_ROOT / p).exists()]
        if existing_paths:
            run_git(["add", "--", *existing_paths], check=False)

        diff_res = run_git(["diff", "--cached", "--quiet"], check=False)
        has_staged = diff_res.returncode != 0

        if has_staged:
            run_git(["commit", "-m", pr.commit_message], env=author_env, check=True)
        elif args.allow_empty:
            run_git(["commit", "--allow-empty", "-m", pr.commit_message], env=author_env, check=True)
        else:
            print(f"  [PR {pr.code}] No staged changes and --allow-empty not set; skipping commit.")

        if args.push:
            git_push_with_token(pr.branch_name, token)
            create_and_maybe_merge_pr(
                pr=pr,
                repo=repo,
                base=args.base,
                token=token,
                do_merge=args.merge,
                no_wait=args.no_wait,
                merge_method=args.merge_method,
            )

        run_git(["checkout", args.base], check=True)
        if args.merge:
            run_git(["branch", "-D", pr.branch_name], check=False)

    print(f"\nCompleted Developer {developer} PR automation ({len(selected)} PRs).")
    return 0
