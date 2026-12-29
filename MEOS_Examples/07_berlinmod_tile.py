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
MEOS example meos/examples/07_berlinmod_tile.c in PyMEOS: the trips of
data/berlinmod_trips.csv are split by spatial tiles of 5 km and their speed by tiles of
10 m/s and one day, and the count, the duration and the distance of each tile are printed.

The durations are added as the intervals of the MEOS functions of pymeos_cffi, printed as
the C program prints them. Run from MobilityDB's meos/examples directory::

    python 07_berlinmod_tile.py
"""

import csv
import sys
import time

from pymeos import STBox, TBox, Temporal, pymeos_finalize, pymeos_initialize
from pymeos_cffi import (
    add_interval_interval,
    interval_cmp,
    interval_in,
    interval_out,
    span_out,
    stbox_out,
    temporal_duration,
)

pymeos_initialize("UTC")
start = time.process_time()

# A trip is up to 400000 characters of HexWKB
csv.field_size_limit(400000)

# The spatial tiles of the trips
trip_extent = STBox("SRID=3857;STBOX X((473212.810151,6578740.528027),(499152.544688,6607165.513683))")
trip_tiles = [row.tile for row in trip_extent.space_tiles(5e3, 5e3, 0, "SRID=3857;Point(0 0)", True)]
# The value and time tiles of the speed of the trips
speed_extent = TBox("TBox XT([0, 35),[2020-06-01, 2020-06-05))")
speed_tiles = [row.tile for row in speed_extent.value_time_tiles_float(10.0, "1 day", 0.0, "2020-06-01", True)]

# The count, the duration and, for the trips, the distance in km of each tile
zero = interval_in("0", -1)
trip_count = [0] * len(trip_tiles)
trip_duration = [zero] * len(trip_tiles)
trip_distance = [0.0] * len(trip_tiles)
speed_count = [0] * len(speed_tiles)
speed_duration = [zero] * len(speed_tiles)

num_records = 0
num_nulls = 0
print("Processing records (one marker per trip)")
with open("data/berlinmod_trips.csv", newline="") as file:
    reader = csv.reader(file)
    next(reader)  # the header line
    for row in reader:
        if len(row) != 5 or "" in row:
            print("Record with missing values ignored")
            num_nulls += 1
            continue
        num_records += 1
        print("*", end="")
        sys.stdout.flush()
        trip = Temporal.from_hexwkb(row[4])

        # Split the trip by the tiles and accumulate the aggregate values
        for i, tile in enumerate(trip_tiles):
            split = trip.at_stbox(tile, False)
            if split is not None:
                trip_count[i] += 1
                trip_distance[i] += split.length() / 1e3
                trip_duration[i] = add_interval_interval(temporal_duration(split._inner, False), trip_duration[i])

        # Split the speed by the tiles and accumulate the aggregate values
        speed = trip.speed()
        for i, tile in enumerate(speed_tiles):
            split = speed.at_tbox(tile)
            if split is not None:
                speed_count[i] += 1
                speed_duration[i] = add_interval_interval(temporal_duration(split._inner, False), speed_duration[i])
print(f"\n{num_records} records read.\n{num_nulls} incomplete records ignored.")

print("-------------\n Trip tiles\n-------------")
for i, tile in enumerate(trip_tiles):
    if interval_cmp(trip_duration[i], zero) != 0:
        print(
            f"Tile: {i}, Box: {stbox_out(tile._inner, 0)}, Count: {trip_count[i]}, "
            f"Duration: {interval_out(trip_duration[i])}, Distance: {trip_distance[i]:f}"
        )

print("\n-------------\n Speed tiles\n-------------")
for i, tile in enumerate(speed_tiles):
    print(
        f"Tile: {i}, Span: {span_out(tile.to_floatspan()._inner, 0)}, "
        f"Period: {span_out(tile.to_tstzspan()._inner, 0)}, Count: {speed_count[i]}, "
        f"Duration: {interval_out(speed_duration[i])}"
    )

print(f"The program took {time.process_time() - start:f} seconds to execute")

pymeos_finalize()
