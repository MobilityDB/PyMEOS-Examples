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
MEOS example meos/examples/03_berlinmod_assemble.c in PyMEOS: the instants of
data/berlinmod_instants.csv, which 05_berlinmod_disassemble writes, are assembled into
one trip per trip identifier, written to data/berlinmod_trips_new.csv.

Run from MobilityDB's meos/examples directory::

    python 03_berlinmod_assemble.py
"""

import csv
import sys
import time

from pymeos import TGeomPointInst, TGeomPointSeq, pymeos_finalize, pymeos_initialize
from pymeos_cffi import temporal_as_hexwkb

# One '*' marker is printed every NUM_INSTS_BATCH instants
NUM_INSTS_BATCH = 1000
# The variant of WKB that states the SRID, WKB_EXTENDED in meos_geo.h
WKB_EXTENDED = 0x04

pymeos_initialize("UTC")
start = time.process_time()

# The instants of each trip, by trip identifier in the order the trips first appear
trips: dict[int, tuple[int, str, int, list[TGeomPointInst]]] = {}
num_records = 0
num_nulls = 0
print(f"Reading the instants (one '*' marker every {NUM_INSTS_BATCH} instants)")
with open("data/berlinmod_instants.csv", newline="") as file:
    reader = csv.reader(file)
    next(reader)  # the header line
    for row in reader:
        if len(row) != 6 or "" in row:
            print("Record with missing values ignored")
            num_nulls += 1
            continue
        num_records += 1
        if num_records % NUM_INSTS_BATCH == 0:
            print("*", end="")
            sys.stdout.flush()
        # The point is in the coordinate system 3857, the timestamp has its time zone offset
        tripid, vehid, day, seq, point, t = row
        _vehid, _day, _seq, instants = trips.setdefault(int(tripid), (int(vehid), day, int(seq), []))
        instants.append(TGeomPointInst(f"{point}@{t}"))
print(f"\n{num_records} records read from file 'berlinmod_instants.csv'.\n{num_nulls} incomplete records ignored.")
print(f"{len(trips)} trips read.")

# Construct the trips and write them
print("Assembled trips written to file 'berlinmod_trips_new.csv'")
with open("data/berlinmod_trips_new.csv", "w") as file:
    file.write("tripid,vehid,day,seqno,trip\n")
    for tripid, (vehid, day, seq, instants) in trips.items():
        trip = TGeomPointSeq.make(instants, True, True, "Linear", True)
        print(f"TripId: {tripid}, Number of input instants: {len(instants)}, Distance travelled {trip.length():f}")
        file.write(f"{tripid},{vehid},{day},{seq},{temporal_as_hexwkb(trip._inner, WKB_EXTENDED)}\n")

print(f"The program took {time.process_time() - start:f} seconds to execute")

pymeos_finalize()
