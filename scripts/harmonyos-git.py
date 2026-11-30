#!/usr/bin/env python3
"""HTTPS transport for Presto-Agent-Skills on HarmonyOS PC; local Git stays native."""

import argparse
import os
from pathlib import Path
import subprocess
import sys

ORIGIN = "https://github.com/Presto-io/Presto-Agent-Skills.git"
DEPS = Path.home() / ".local/share/presto-git/dulwich-1.2.22"


class WorkflowError(Exception):
    pass


def branch_ref(branch):
    from dulwich.refs import check_ref_format

    ref = b"refs/heads/" + branch.encode("ascii")
    if branch.startswith("-") or not check_ref_format(ref):
        raise WorkflowError("请提供有效的本地分支名。")
    return ref


def remote_tip(client, path, ref):
    tip = client.get_refs(path).refs.get(ref)
    if tip is None:
        raise WorkflowError("远端没有该分支。")
    return tip


def fetch(repo, client, path, branch):
    ref = branch_ref(branch)
    tracking = b"refs/remotes/origin/" + branch.encode("ascii")
    old = repo.refs.read_ref(tracking)
    if old is not None and old.startswith(b"ref: "):
        raise WorkflowError("拒绝更新符号形式的远端跟踪引用。")

    def wants(refs, **_kwargs):
        tip = refs.get(ref)
        if tip is None:
            raise WorkflowError("远端没有该分支；没有改动跟踪引用。")
        return [] if tip in repo.object_store else [tip]

    result = client.fetch(path, repo, determine_wants=wants)
    tip = result.refs.get(ref)
    from dulwich.objects import Commit

    if tip is None or not isinstance(repo[tip], Commit):
        raise WorkflowError("没有抓取到有效的远端提交。")
    updated = (repo.refs.add_if_new(tracking, tip, message=b"harmonyos-git fetch") if old is None
               else repo.refs.set_if_equals(tracking, old, tip, message=b"harmonyos-git fetch"))
    if not updated:
        raise WorkflowError("远端跟踪引用被其他进程更新；请重新抓取。")
    return tip


def push(repo, client, path, branch, expected):
    from dulwich.porcelain import check_diverged

    ref = branch_ref(branch)
    if branch.lower() in {"main", "master", "head"}:
        raise WorkflowError("不允许推送主分支；请使用主题分支。")
    tip = repo.refs[ref]
    if tip.decode("ascii") != expected:
        raise WorkflowError("分支提交与审阅 SHA 不符；请重新审阅。")

    def update(refs):
        if ref in refs:
            check_diverged(repo, refs[ref], tip)
        return {ref: tip}

    result = client.send_pack(path, update, repo.generate_pack_data)
    if any(error is not None for error in (result.ref_status or {}).values()):
        raise WorkflowError("远端拒绝了更新；检查分支权限与保护规则。")
    if remote_tip(client, path, ref) != tip:
        raise WorkflowError("无法确认远端分支指向已审阅提交；请先查询再决定是否重试。")
    return tip


def github_client(token):
    import certifi
    import urllib3
    from dulwich.client import get_transport_and_path
    from dulwich.config import ConfigFile

    # Do not inherit git URL rewrites, proxy settings or insecure TLS options.
    pool = urllib3.PoolManager(ca_certs=certifi.where(), cert_reqs="CERT_REQUIRED",
                              retries=False, timeout=30)
    client, path = get_transport_and_path(ORIGIN, config=ConfigFile(), username="x-access-token",
                                          password=token, pool_manager=pool, timeout=30)
    return client, path.encode("ascii")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    for action in ("remote-tip", "fetch"):
        sub.add_parser(action).add_argument("branch", nargs="?", default="main")
    publication = sub.add_parser("push")
    publication.add_argument("branch")
    publication.add_argument("--reviewed-sha", required=True)
    args = parser.parse_args()
    if DEPS.is_dir():
        sys.path.insert(0, str(DEPS))
    token = ""
    try:
        from dulwich.repo import Repo
        from dulwich.porcelain import DivergedBranches
    except ImportError:
        print("缺少传输依赖；请按 HarmonyOS 开发指南安装。", file=sys.stderr)
        return 1

    try:
        ref = branch_ref(args.branch)
        with Repo.discover(os.getcwd()) as repo:
            if repo.get_config().get((b"remote", b"origin"), b"url") != ORIGIN.encode("ascii"):
                raise WorkflowError(f"origin 必须是 {ORIGIN}；脚本不修改远端配置。")
            auth = subprocess.run(["gh", "auth", "token", "--hostname", "github.com"],
                                  capture_output=True, text=True, timeout=15, check=False)
            token = auth.stdout.strip()
            if auth.returncode != 0 or not token:
                raise WorkflowError("GitHub CLI 未登录；请先执行 gh auth login --web。")
            client, path = github_client(token)
            if args.command == "remote-tip":
                tip = remote_tip(client, path, ref)
            elif args.command == "fetch":
                tip = fetch(repo, client, path, args.branch)
            else:
                tip = push(repo, client, path, args.branch, args.reviewed_sha)
        print(f"{args.command}: {args.branch} {tip.decode('ascii')}")
        return 0
    except DivergedBranches:
        print("拒绝非快进推送：先抓取该远端分支，检查并整合差异。", file=sys.stderr)
    except WorkflowError as exc:
        print(str(exc), file=sys.stderr)
    except Exception as exc:
        # Do not emit external exception bodies that may contain credentials.
        print(f"操作未确认成功（{type(exc).__name__}）。检查依赖、分支、登录和网络；推送后建议先查询远端。",
              file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
