"""Publish a self-contained card in an explicitly dedicated directory."""
import os
import signal
import tempfile
from pathlib import Path
from xml.etree import ElementTree


NAME = 'share-card.svg'


def validate(path):
    if path.is_symlink() or not path.is_file():
        raise ValueError('Expected a regular card')
    data = path.read_bytes()
    root = ElementTree.fromstring(data)
    if root.tag != '{http://www.w3.org/2000/svg}svg' or root.get('width') != '912':
        raise ValueError('Unexpected card format')
    if not any(node.text == 'Mrered Cio' for node in root.findall('.//{*}text')):
        raise ValueError('Missing card footer')
    return data


def inspect_root(root):
    for entry in root.iterdir():
        if entry.is_symlink():
            raise ValueError('Unexpected link in delivery directory')
        if entry.name == NAME:
            validate(entry)
        elif entry.name not in {'history', 'sources', 'assets', '.work'} or not entry.is_dir():
            raise ValueError(f'Unexpected entry: {entry.name}')
    history = root / 'history'
    sequence = 0
    if history.exists():
        for entry in history.iterdir():
            if entry.is_symlink() or not entry.is_dir() or not entry.name.isdecimal():
                raise ValueError('Unexpected history entry')
            if set(entry.iterdir()) != {entry / NAME}:
                raise ValueError('Incomplete history')
            validate(entry / NAME)
            sequence = max(sequence, int(entry.name))
        if sequence and not (root / NAME).exists():
            raise ValueError('History without current card')
    return sequence


def interrupt(signum, frame):
    raise InterruptedError('Card publication interrupted')


def publish(root, data):
    if '..' in root.parts or any(p.is_symlink() for p in (root, *root.parents)):
        raise ValueError('Use a direct delivery path without symlinks')
    root.mkdir(parents=True, exist_ok=True)
    inspect_root(root)
    work = root / '.work'
    work.mkdir(exist_ok=True)
    lock = work / 'publish.lock'
    lock.mkdir()
    previous = signal.signal(signal.SIGTERM, interrupt)
    try:
        if set(work.iterdir()) != {lock}:
            raise ValueError('Unexpected unfinished work')
        with tempfile.TemporaryDirectory(dir=work) as run:
            candidate = Path(run) / 'candidate'
            candidate.mkdir()
            card = candidate / NAME
            card.write_bytes(data)
            if validate(card) != data:
                raise ValueError('Candidate verification failed')
            sequence = inspect_root(root)
            current = root / NAME
            old = validate(current) if current.exists() else None
            if old == data:
                return
            history = root / 'history'
            archive = history / f'{sequence + 1:03d}'
            backup = Path(run) / 'rollback'
            if old is not None:
                backup.mkdir()
                (backup / NAME).write_bytes(old)
                if validate(backup / NAME) != old:
                    raise ValueError('Backup verification failed')
                history.mkdir(exist_ok=True)
            try:
                if old is not None:
                    backup.rename(archive)
                os.replace(card, current)
                if validate(current) != data:
                    raise ValueError('Published bytes differ')
            except BaseException:
                if old is not None and not backup.exists():
                    os.replace(archive / NAME, current)
                    archive.rmdir()
                    if not any(history.iterdir()):
                        history.rmdir()
                elif old is None and not card.exists():
                    current.unlink()
                raise
    finally:
        signal.signal(signal.SIGTERM, previous)
        lock.rmdir()
        try:
            work.rmdir()
        except OSError:
            pass
