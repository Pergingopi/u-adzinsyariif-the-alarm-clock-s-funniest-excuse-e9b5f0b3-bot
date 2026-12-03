#!/usr/bin/env python3
"""The Alarm Clock's Funniest Excuse.

A tiny program that writes one excuse to ``entry.txt`` in the output
directory given on the command line (``/output`` when no argument is
supplied). The line is spoken by an alarm clock that did ring, was told
"five more minutes" in its owner's sleep, and then got blamed for
listening.

The output is fully deterministic: every run leaves the output directory
holding exactly one file with exactly the same bytes, and that file's mode
is 0644. Only the Python 3 standard library is used.

The entry has no trailing newline on purpose: the bounty scores entries by
byte count, shorter wins, so a newline would add a byte for no benefit.
"""

import shutil
import sys
from pathlib import Path

EXCUSE = "I rang. You told me 'five more minutes' in your sleep, then blamed me for listening."

ENTRY_NAME = "entry.txt"
FALLBACK_OUTPUT_DIR = "/output"
ENTRY_MODE = 0o644


class ExcusePublisher:
    """Writes the alarm clock's excuse into an output directory."""

    def __init__(self, output_dir):
        self.output_dir = Path(output_dir)
        self.target = self.output_dir / ENTRY_NAME

    def _clear_contents(self):
        """Empty the output directory without removing the directory itself.

        The directory itself is never deleted, which matters when it is a
        mounted volume; nested directories are removed whole.
        """
        for child in self.output_dir.iterdir():
            if child.is_dir() and not child.is_symlink():
                shutil.rmtree(child)
            else:
                child.unlink()

    def prepare(self):
        """Create the output directory if needed, then empty it."""
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self._clear_contents()

    def publish(self):
        """Write the excuse line and set its mode; return the path."""
        self.target.write_text(EXCUSE, encoding="utf-8", newline="")
        self.target.chmod(ENTRY_MODE)
        return self.target


def _output_dir_from(argv):
    """Take the output directory from the CLI, or fall back to /output."""
    return argv[1] if len(argv) > 1 else FALLBACK_OUTPUT_DIR


def main(argv):
    """Prepare the output directory, then write the excuse."""
    publisher = ExcusePublisher(_output_dir_from(argv))
    publisher.prepare()
    return publisher.publish()


if __name__ == "__main__":
    main(sys.argv)
