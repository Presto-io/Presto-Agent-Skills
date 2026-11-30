"""Exercise descriptor-only evidence path traversal on restricted hosts."""
import errno
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
from graduate_resume_render import _open_root_no_follow


@unittest.skipUnless(hasattr(os, 'O_PATH') and hasattr(os, 'O_NOFOLLOW'), 'O_PATH unavailable')
class EvidencePathTests(unittest.TestCase):
    def test_root_read_denied_walks_from_root_handle(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / 'evidence'
            real_open = os.open
            calls = []
            def restricted(path, flags, *args, **kwargs):
                calls.append((os.fspath(path), kwargs.get('dir_fd'), flags))
                if os.fspath(path) == '/' and not flags & os.O_PATH:
                    raise PermissionError(errno.EACCES, 'denied')
                return real_open(path, flags, *args, **kwargs)
            with mock.patch('graduate_resume_render.os.open', side_effect=restricted):
                fd = _open_root_no_follow(target, create=True)
                os.close(fd)
            self.assertTrue(target.is_dir())
            self.assertTrue(all(path == '/' or (dirfd is not None and '/' not in path)
                                for path, dirfd, flags in calls))

    def test_symlink_ancestor_and_unavailable_root_fail_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            outside = root / 'outside'; outside.mkdir()
            link = root / 'link'; link.symlink_to(outside, target_is_directory=True)
            with self.assertRaises(OSError):
                _open_root_no_follow(link / 'evidence', create=True)
            self.assertFalse((outside / 'evidence').exists())
            real_open = os.open
            def denied(path, flags, *args, **kwargs):
                if os.fspath(path) == '/':
                    raise PermissionError(errno.EACCES, 'denied')
                return real_open(path, flags, *args, **kwargs)
            with mock.patch('graduate_resume_render.os.open', side_effect=denied):
                with self.assertRaises(PermissionError):
                    _open_root_no_follow(root / 'uncreated', create=True)
            self.assertFalse((root / 'uncreated').exists())


if __name__ == '__main__':
    unittest.main()
