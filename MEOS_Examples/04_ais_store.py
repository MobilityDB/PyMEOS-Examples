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
MEOS example meos/examples/04_ais_store.c in PyMEOS: the AIS records of
data/ais_instants.csv are stored in a MobilityDB database, one row per record holding its
location and its speed over ground (SOG) as temporal instants.

The program connects through psycopg (``pip install "psycopg[binary]"``) to a database with
the MobilityDB extension. Run from MobilityDB's meos/examples directory, the connection
string as argument::

    python 04_ais_store.py "host=localhost user=postgres dbname=test"
"""

import csv
import sys
import time

import psycopg
from pymeos import TFloatInst, TGeogPointInst, pymeos_finalize, pymeos_initialize

# One '*' marker is printed every NUM_INSTS_BATCH instants
NUM_INSTS_BATCH = 10000
# Number of inserts that are sent in bulk
NUM_BULK_INSERT = 20

start = time.process_time()
conninfo = sys.argv[1] if len(sys.argv) > 1 else "host=localhost dbname=test"


def insert(cursor: psycopg.Cursor, records: list[tuple[int, str, str]]) -> None:
    """Store the records with one INSERT, a temporal value sent as its text."""
    values = ", ".join(["(%s, %s, %s)"] * len(records))
    cursor.execute(
        f"INSERT INTO public.AISInstants(MMSI, location, SOG) VALUES {values}",
        [value for record in records for value in record],
    )


# One transaction holds the whole program: it is committed when the block ends
with psycopg.connect(conninfo) as conn, conn.cursor() as cursor:
    # Only the names of the system catalog are read without their schema
    cursor.execute("SELECT pg_catalog.set_config('search_path', '', false)")

    pymeos_initialize("UTC")

    print("Creating the table in the database")
    cursor.execute("DROP TABLE IF EXISTS public.AISInstants")
    cursor.execute("CREATE TABLE public.AISInstants(MMSI integer, location public.tgeogpoint, SOG public.tfloat)")

    num_records = 0
    num_nulls = 0
    records: list[tuple[int, str, str]] = []
    print(f"Reading the instants (one '*' marker every {NUM_INSTS_BATCH} instants)")
    with open("data/ais_instants.csv", newline="") as file:
        reader = csv.reader(file)
        next(reader)  # the header line
        for row in reader:
            if len(row) != 5 or "" in row:
                print("Record with missing values ignored")
                num_nulls += 1
                continue
            num_records += 1
            if num_records % NUM_INSTS_BATCH == 0:
                print("*", end="")
                sys.stdout.flush()
            # The coordinates are WGS84 longitude and latitude, and the timestamps are in UTC
            t, mmsi, latitude, longitude, sog = row
            location = TGeogPointInst(f"SRID=4326;Point({longitude} {latitude})@{t}")
            speed = TFloatInst(f"{sog}@{t}")
            records.append((int(mmsi), location.as_ewkt(), str(speed)))
            if len(records) == NUM_BULK_INSERT:
                insert(cursor, records)
                records.clear()
    if records:
        insert(cursor, records)
    print(f"\n{num_records} records read.\n{num_nulls} incomplete records ignored.")

    cursor.execute("SELECT COUNT(*) FROM public.AISInstants")
    print(f"Query 'SELECT COUNT(*) FROM public.AISInstants' returned {cursor.fetchone()[0]}")

print(f"The program took {time.process_time() - start:f} seconds to execute")

pymeos_finalize()
