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
MEOS example meos/examples/09_berlinmod_aggregate.c in PyMEOS: the extent of the trips of
data/berlinmod_trips.csv and their temporal count by hour.

Run from MobilityDB's meos/examples directory::

    python 09_berlinmod_aggregate.py
"""

import csv
import time

from pymeos import Temporal, TGeomPoint, TsTzSpanSet, pymeos_finalize, pymeos_initialize
from pymeos_cffi import stbox_out, temporal_out

pymeos_initialize("UTC")
start = time.process_time()

# A trip is up to 400000 characters of HexWKB
csv.field_size_limit(400000)

# Read the trips
with open("data/berlinmod_trips.csv", newline="") as file:
    reader = csv.reader(file)
    next(reader)  # the header line
    trips = [Temporal.from_hexwkb(trip) for _tripid, _vehid, _day, _seq, trip in reader]
print(f"\n{len(trips)} trip records read\n")

# The extent of the trips
extent = TGeomPoint.extent(trips)
print("Extent\n------\n")
print(f"{stbox_out(extent._inner, 6)}\n")

# The temporal count of the time of the trips at an hour granularity
hours = [trip.time().tprecision("1 hour", "2020-06-01") for trip in trips]
count = TsTzSpanSet.t_count(hours)
print("Temporal count\n--------------\n")
for seq in count.sequences():
    print(temporal_out(seq._inner, 0))

print(f"The program took {time.process_time() - start:f} seconds to execute")

pymeos_finalize()
