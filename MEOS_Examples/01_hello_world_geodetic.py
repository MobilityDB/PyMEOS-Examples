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
MEOS example meos/examples/01_hello_world_geodetic.c in PyMEOS: each temporal
geography point is read from its WKT and printed as its WKT and its MF-JSON, which
names the spatial reference system EPSG:4326.

Run from MobilityDB's meos/examples directory::

    python 01_hello_world_geodetic.py
"""

from pymeos import TGeogPointInst, TGeogPointSeq, TGeogPointSeqSet, pymeos_finalize, pymeos_initialize

pymeos_initialize("UTC")

SRS = "EPSG:4326"

# Input temporal points in WKT format
inst_wkt = "POINT(1 1)@2000-01-01"
seq_disc_wkt = "{POINT(1 1)@2000-01-01, POINT(2 2)@2000-01-02}"
seq_linear_wkt = "[POINT(1 1)@2000-01-01, POINT(2 2)@2000-01-02]"
seq_step_wkt = "Interp=Step;[POINT(1 1)@2000-01-01, POINT(2 2)@2000-01-02]"
ss_linear_wkt = "{[POINT(1 1)@2000-01-01, POINT(2 2)@2000-01-02],[POINT(3 3)@2000-01-03, POINT(3 3)@2000-01-04]}"
ss_step_wkt = (
    "Interp=Step;{[POINT(1 1)@2000-01-01, POINT(2 2)@2000-01-02],[POINT(3 3)@2000-01-03, POINT(3 3)@2000-01-04]}"
)

# Read each WKT into a temporal point of the subtype it states, and print it with its
# MF-JSON, the title of the instant followed by an empty line as in the C program
for cls, title, wkt in [
    (TGeogPointInst, "Temporal Instant", inst_wkt),
    (TGeogPointSeq, "Temporal Sequence with Discrete Interpolation", seq_disc_wkt),
    (TGeogPointSeq, "Temporal Sequence with Linear Interpolation", seq_linear_wkt),
    (TGeogPointSeq, "Temporal Sequence with Step Interpolation", seq_step_wkt),
    (TGeogPointSeqSet, "Temporal Sequence Set with Linear Interpolation", ss_linear_wkt),
    (TGeogPointSeqSet, "Temporal Sequence Set with Step Interpolation", ss_step_wkt),
]:
    # The C program rules a title with Step interpolation one character shorter
    rule = "-" * (len(title) + (3 if "Step" in title else 4))
    after = "\n" if cls is TGeogPointInst else ""
    mfjson = cls(wkt).as_mfjson(True, 3, 6, SRS)
    print(f"\n{rule}\n| {title} |\n{rule}\n{after}WKT:\n----\n{wkt}\n\nMF-JSON:\n--------\n{mfjson}")

pymeos_finalize()
