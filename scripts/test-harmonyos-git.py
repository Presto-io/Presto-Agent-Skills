#!/usr/bin/env python3
"""Exercise native local Git plus Dulwich smart HTTP without GitHub writes."""

import importlib.util
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import unittest
from wsgiref.simple_server import WSGIRequestHandler, make_server

spec = importlib.util.spec_from_file_location("harmonyos_git", Path(__file__).with_name("harmonyos-git.py"))
workflow = importlib.util.module_from_spec(spec)
spec.loader.exec_module(workflow)
if workflow.DEPS.is_dir():
    sys.path.insert(0, str(workflow.DEPS))

from dulwich.client import get_transport_and_path
from dulwich.porcelain import DivergedBranches
from dulwich.repo import Repo
from dulwich.server import DictBackend
from dulwich.web import make_wsgi_chain


class QuietHandler(WSGIRequestHandler):
    def log_message(self, *args):
        pass


def git(root, *args):
    return subprocess.check_output(
        ["git", "-c", "maintenance.auto=false", "-c", "user.name=Presto fixture",
         "-c", "user.email=presto@example.invalid", "-C", str(root), *args], text=True, timeout=30,
    ).strip()


def commit(root, name):
    (root / name).write_text(name, encoding="utf-8")
    git(root, "add", "--", name)
    git(root, "commit", "-m", name)
    return git(root, "rev-parse", "HEAD")


class WorkflowTests(unittest.TestCase):
    def test_native_commits_and_http_roundtrip(self):
        with tempfile.TemporaryDirectory(prefix="presto-git-smoke-") as temporary:
            root = Path(temporary)
            source, consumer, remote = (root / name for name in ("source", "consumer", "remote.git"))
            for directory in (source, consumer, remote):
                directory.mkdir()
            git(source, "init", "-b", "topic")
            git(consumer, "init", "-b", "topic")
            git(remote, "init", "--bare", "-b", "topic")
            with Repo(str(remote)) as bare:
                app = make_wsgi_chain(DictBackend({b"/remote.git": bare, "/remote.git": bare}))
                # wsgiref does not decode chunked requests; use urllib3 buffering
                # only in the local harness, not in the production client.
                with make_server("127.0.0.1", 0, app, handler_class=QuietHandler) as server:
                    thread = threading.Thread(target=server.serve_forever, daemon=True)
                    thread.start()
                    try:
                        self.roundtrip(source, consumer, server.server_port)
                    finally:
                        server.shutdown()
                        thread.join(timeout=5)

    def roundtrip(self, source, consumer, port):
        import urllib3

        class BufferedPool(urllib3.PoolManager):
            def request(self, method, url, body=None, **kwargs):
                if body is not None and not isinstance(body, bytes):
                    body = b"".join(body)
                return super().request(method, url, body=body, **kwargs)

        client, path = get_transport_and_path(
            f"http://127.0.0.1:{port}/remote.git", timeout=15, pool_manager=BufferedPool(retries=False),
        )
        path = path.encode()
        first = commit(source, "first.txt")
        with Repo(str(source)) as writer, Repo(str(consumer)) as reader:
            with self.assertRaisesRegex(workflow.WorkflowError, "审阅 SHA"):
                workflow.push(writer, client, path, "topic", "0" * 40)
            with self.assertRaisesRegex(workflow.WorkflowError, "主分支"):
                workflow.push(writer, client, path, "main", first)
            self.assertEqual(workflow.push(writer, client, path, "topic", first).decode(), first)
            self.assertEqual(workflow.fetch(reader, client, path, "topic").decode(), first)
            self.assertEqual(workflow.fetch(reader, client, path, "topic").decode(), first)
            with self.assertRaisesRegex(workflow.WorkflowError, "没有该分支"):
                workflow.fetch(reader, client, path, "absent")
            self.assertEqual(git(consumer, "rev-parse", "refs/remotes/origin/topic"), first)
            git(consumer, "switch", "--detach", "refs/remotes/origin/topic")
            git(consumer, "switch", "-c", "topic")
            second = commit(source, "second.txt")
            self.assertEqual(workflow.push(writer, client, path, "topic", second).decode(), second)
            self.assertEqual(workflow.fetch(reader, client, path, "topic").decode(), second)
            git(consumer, "merge", "--ff-only", "refs/remotes/origin/topic")
            self.assertEqual(git(consumer, "rev-parse", "HEAD"), second)
            local = commit(consumer, "local.txt")
            third = commit(source, "third.txt")
            self.assertEqual(workflow.push(writer, client, path, "topic", third).decode(), third)
            self.assertEqual(workflow.fetch(reader, client, path, "topic").decode(), third)
            with self.assertRaises(DivergedBranches):
                workflow.push(reader, client, path, "topic", local)
            self.assertEqual(workflow.remote_tip(client, path, b"refs/heads/topic").decode(), third)
            self.assertEqual(git(consumer, "rev-parse", "HEAD"), local)


if __name__ == "__main__":
    unittest.main()
