#!/usr/bin/env python3
"""Trigger the Ascend wheel workflow on GitHub and check the resulting run."""

import argparse
import json
import os
import sys
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


def github_api(path, token, payload=None):
    request = Request(
        f"https://api.github.com/{path}",
        data=json.dumps(payload).encode() if payload is not None else None,
        headers={
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "X-GitHub-Api-Version": "2026-03-10",
        },
    )
    with urlopen(request, timeout=30) as response:
        return json.load(response)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", default=os.getenv("GH_REPO", "triton-lang/triton-ascend"),
                        help="GitHub OWNER/REPO (default: GH_REPO or triton-lang/triton-ascend)")
    commands = parser.add_subparsers(dest="command", required=True)
    trigger = commands.add_parser("trigger", help="Dispatch the workflow and print its run ID")
    trigger.add_argument("--workflow", choices=("ascend-wheels.yml", "wheels.yml"), default="ascend-wheels.yml",
                         help="Workflow filename registered on the repository's default branch")
    trigger.add_argument("--ref", default="main", help="Workflow branch or tag (default: main)")
    trigger.add_argument("--npuir-archive", help="Optional workflow input, e.g. npu-ir-latest")
    status = commands.add_parser("status", help="Print the current status and, if completed, the conclusion")
    wait = commands.add_parser("wait", help="Poll every 60 seconds, exiting 0 only on success")
    for command in (status, wait):
        command.add_argument("run_id", type=int, help="ID printed by trigger")
    args = parser.parse_args()

    token = os.getenv("GH_TOKEN")
    if not token:
        parser.error("Set GH_TOKEN to a GitHub token with access to the repository")

    actions = f"repos/{args.repo}/actions"
    if args.command == "trigger":
        payload = {"ref": args.ref}
        if args.npuir_archive:
            payload["inputs"] = {"npuir_archive": args.npuir_archive}
        result = github_api(f"{actions}/workflows/{args.workflow}/dispatches", token, payload)
        run_id = result["workflow_run_id"]
        print(f"https://github.com/{args.repo}/actions/runs/{run_id}", file=sys.stderr)
        print(run_id)
        return 0

    previous = None
    while True:
        run = github_api(f"{actions}/runs/{args.run_id}", token)
        state = run["status"]
        completed = state == "completed"
        message = f"{state} {run['conclusion']}" if completed else state
        if message != previous:
            print(message, flush=True)
            previous = message
        if args.command == "status":
            return 0
        if completed:
            return 0 if run["conclusion"] == "success" else 1
        time.sleep(60)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except HTTPError as exc:
        sys.exit(f"GitHub API returned HTTP {exc.code} {exc.reason} for {exc.url}")
    except (URLError, TimeoutError, ValueError, KeyError) as exc:
        sys.exit(f"Could not read the GitHub API response: {exc}")
