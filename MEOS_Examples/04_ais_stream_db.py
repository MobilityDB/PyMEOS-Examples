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
MEOS example meos/examples/04_ais_stream_db.c in PyMEOS: the AIS records of
data/ais_instants.csv are appended to one expandable sequence per ship, sent to a
MobilityDB database each time it holds 1000 instants and restarted with its last two.

The expandable sequences are those of the MEOS functions of pymeos_cffi, as the C program
calls them. The program connects through psycopg (``pip install "psycopg[binary]"``) to a
database with the MobilityDB extension. Run from MobilityDB's meos/examples directory, the
connection string as argument::

    python 04_ais_stream_db.py "host=localhost user=postgres dbname=test"
"""

import csv
import sys
import time

import psycopg
from pymeos import TGeogPointInst, pymeos_finalize, pymeos_initialize
from pymeos_cffi import (
    interpType,
    temporal_append_tinstant,
    temporal_num_instants,
    tsequence_make_exp,
    tsequence_out,
    tsequence_restart,
)

# Number of instants to send in batch to the database
NUM_INSTS_BATCH = 1000
# Number of instants to keep when restarting a sequence
NUM_INSTS_KEEP = 2
# Maximum number of trips
MAX_TRIPS = 5

start = time.process_time()
conninfo = sys.argv[1] if len(sys.argv) > 1 else "host=localhost dbname=test"

# Each statement is its own transaction, so a trip sent is in the database at once
with psycopg.connect(conninfo, autocommit=True) as conn, conn.cursor() as cursor:
    # Only the names of the system catalog are read without their schema
    cursor.execute("SELECT pg_catalog.set_config('search_path', '', false)")

    print("Creating the table AISTrips in the database")
    cursor.execute("DROP TABLE IF EXISTS public.AISTrips")
    cursor.execute("CREATE TABLE public.AISTrips(MMSI integer PRIMARY KEY, trip public.tgeogpoint)")

    pymeos_initialize("UTC")
    print(
        f"Accumulating {NUM_INSTS_BATCH} instants before sending them to the database\n"
        "(one '*' marker every database update)"
    )

    # The expandable sequence of each ship, by MMSI
    trips = {}
    num_records = 0
    num_nulls = 0
    num_writes = 0
    with open("data/ais_instants.csv", newline="") as file:
        reader = csv.reader(file)
        next(reader)  # the header line
        for row in reader:
            if len(row) != 5 or "" in row:
                print("Record with missing values ignored")
                num_nulls += 1
                continue
            num_records += 1
            # The coordinates are WGS84 longitude and latitude, and the timestamps are in UTC
            t, mmsi, latitude, longitude, _sog = row
            mmsi = int(mmsi)
            if mmsi not in trips and len(trips) == MAX_TRIPS:
                print(f"The maximum number of ships in the input file is bigger than {MAX_TRIPS}", end="")
                sys.exit(1)

            # Send the trip to the database when it holds the maximum number of instants
            if mmsi in trips and temporal_num_instants(trips[mmsi]) == NUM_INSTS_BATCH:
                cursor.execute(
                    "INSERT INTO public.AISTrips(MMSI, trip) VALUES (%s, %s) ON CONFLICT (MMSI) DO "
                    "UPDATE SET trip = public.update(AISTrips.trip, EXCLUDED.trip, true)",
                    (mmsi, tsequence_out(trips[mmsi], 15)),
                )
                num_writes += 1
                print("*", end="")
                sys.stdout.flush()
                # Restart the sequence by only keeping the last instants
                tsequence_restart(trips[mmsi], NUM_INSTS_KEEP)

            # Append the observation to the trip of its ship
            inst = TGeogPointInst(f"SRID=4326;Point({longitude} {latitude})@{t}")._inner
            if mmsi not in trips:
                trips[mmsi] = tsequence_make_exp([inst], 1, NUM_INSTS_BATCH, True, True, interpType.LINEAR, False)
            else:
                trips[mmsi] = temporal_append_tinstant(trips[mmsi], inst, interpType.LINEAR, 0.0, None, True)
    print(f"\n{num_records} records read\n{num_nulls} incomplete records ignored\n{num_writes} writes to the database")

    query = "SELECT MMSI, public.numInstants(trip) FROM public.AISTrips;"
    cursor.execute(query)
    print(f"Result of the query '{query}'\n")
    print("   mmsi    | numinstants")
    print("-----------+-------------")
    for mmsi, num_instants in cursor:
        print(f" {mmsi} |     {num_instants}")

print(f"The program took {time.process_time() - start:f} seconds to execute")

pymeos_finalize()
