# This MobilityDB code is provided under The PostgreSQL License.
# Copyright (c) 2020-2026, Université libre de Bruxelles and MobilityDB
# contributors
#
# Permission to use, copy, modify, and distribute this software and its
# documentation for any purpose, without fee, and without a written
# agreement is hereby granted, provided that the above copyright notice and
# this paragraph and the following two paragraphs appear in all copies.
#
# IN NO EVENT SHALL UNIVERSITE LIBRE DE BRUXELLES BE LIABLE TO ANY PARTY FOR
# DIRECT, INDIRECT, SPECIAL, INCIDENTAL, OR CONSEQUENTIAL DAMAGES, INCLUDING
# LOST PROFITS, ARISING OUT OF THE USE OF THIS SOFTWARE AND ITS DOCUMENTATION,
# EVEN IF UNIVERSITE LIBRE DE BRUXELLES HAS BEEN ADVISED OF THE POSSIBILITY
# OF SUCH DAMAGE.
#
# UNIVERSITE LIBRE DE BRUXELLES SPECIFICALLY DISCLAIMS ANY WARRANTIES,
# INCLUDING, BUT NOT LIMITED TO, THE IMPLIED WARRANTIES OF MERCHANTABILITY
# AND FITNESS FOR A PARTICULAR PURPOSE. THE SOFTWARE PROVIDED HEREUNDER IS ON
# AN "AS IS" BASIS, AND UNIVERSITE LIBRE DE BRUXELLES HAS NO OBLIGATIONS TO
# PROVIDE MAINTENANCE, SUPPORT, UPDATES, ENHANCEMENTS, OR MODIFICATIONS.

"""
Hold each program under MEOS_Examples to the C program it ports.

MEOS_Examples/<name>.py ports MobilityDB's meos/examples/<name>.c. For each port this builds
the C program against the installed libmeos (found through pkg-config), runs it and the port
in UTC, each in its own copy of meos/examples, the directory whose data/ both read and write,
and fails when the two print anything different, the C program's elapsed-time line aside,
since no two runs share it, or leave a different file in data/.

A program that stores its data in a database (its C source includes libpq-fe.h) takes a
connection string as argument. It runs when --conninfo gives one, to a database with the
MobilityDB extension, whose tables AISInstants and AISTrips it creates again.

Usage: python tools/compare_examples.py [--conninfo CONNINFO] <MobilityDB checkout> [<name>...]
The names, such as 02_ais_read, are the ports to run, all of them when none is given.
"""

import argparse
import difflib
import filecmp
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ELAPSED = re.compile(r"^The program took .* seconds to execute$")


def pkg_config(*packages: str) -> list[str]:
    """The compiler and linker flags of the packages."""
    run = subprocess.run(["pkg-config", "--cflags", "--libs", *packages], capture_output=True, text=True, check=True)
    return run.stdout.split()


def printed(cmd: list[str], cwd: Path) -> list[str] | None:
    """The lines a program prints in UTC from cwd, its elapsed-time line aside, or None when
    it fails, its error output then printed."""
    run = subprocess.run(cmd, cwd=cwd, env=dict(os.environ, TZ="UTC"), capture_output=True, text=True)
    if run.returncode != 0:
        print(f"::error::{cmd[0]} {Path(cmd[1]).name if len(cmd) > 1 else ''} exited with {run.returncode}:")
        print(run.stderr)
        return None
    return [line for line in run.stdout.splitlines() if not ELAPSED.match(line)]


def different_files(c_data: Path, py_data: Path) -> list[str]:
    """The files of the two data directories that are not the same, by name."""
    names = sorted({f.name for d in (c_data, py_data) for f in d.iterdir()})
    _same, different, missing = filecmp.cmpfiles(c_data, py_data, names, shallow=False)
    return sorted(different + missing)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("mobilitydb", type=Path, help="the MobilityDB checkout whose meos/examples the ports port")
    ap.add_argument("names", nargs="*", metavar="name", help="the ports to run, all of them when none is given")
    ap.add_argument("--conninfo", help="the database of the programs that store their data in one")
    args = ap.parse_args()
    examples = args.mobilitydb.resolve() / "meos" / "examples"

    ports = [ROOT / "MEOS_Examples" / f"{n}.py" for n in args.names] or sorted((ROOT / "MEOS_Examples").glob("*.py"))
    if not ports:
        print("::error::MEOS_Examples holds no program")
        return 1
    failed = False
    for port in ports:
        name = port.stem
        source = examples / f"{name}.c"
        database = "libpq-fe.h" in source.read_text()
        if database and args.conninfo is None:
            print(f"not run: {name} stores its data in a database, which --conninfo gives")
            continue
        conninfo = [args.conninfo] if database else []
        flags = pkg_config("meos", *(["libpq"] if database else []))
        with tempfile.TemporaryDirectory() as tmp:
            c_dir, py_dir, program = Path(tmp) / "c", Path(tmp) / "py", Path(tmp) / name
            shutil.copytree(examples, c_dir)
            shutil.copytree(examples, py_dir)
            subprocess.run(["cc", "-o", str(program), str(source), *flags, "-lm"], check=True)
            c_lines = printed([str(program), *conninfo], c_dir)
            py_lines = printed([sys.executable, str(port), *conninfo], py_dir)
            if c_lines is None or py_lines is None:
                failed = True
                continue
            files = different_files(c_dir / "data", py_dir / "data")
            for file in files:
                failed = True
                print(f"::error::MEOS_Examples/{name}.py leaves a data/{file} that meos/examples/{name}.c does not")
        if c_lines != py_lines:
            failed = True
            print(f"::error::MEOS_Examples/{name}.py prints what meos/examples/{name}.c does not:")
            diff = difflib.unified_diff(c_lines, py_lines, f"{name}.c", f"{name}.py", lineterm="")
            print("\n".join(list(diff)[:40]))
        elif not files:
            print(f"same output: MEOS_Examples/{name}.py and meos/examples/{name}.c ({len(c_lines)} lines)")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
