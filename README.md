# PyMEOS Examples


The examples provided are divided in three folders:
- [MEOS Examples](./MEOS_Examples)  
  Ports of the C programs in [meos/examples](https://github.com/MobilityDB/MobilityDB/tree/master/meos/examples)
  of MobilityDB, each with the name of its C program and the same output:

  | Program | What it does |
  |---|---|
  | [01_hello_world](./MEOS_Examples/01_hello_world.py), [01_hello_world_geodetic](./MEOS_Examples/01_hello_world_geodetic.py) | Prints temporal points as WKT and MF-JSON |
  | [02_ais_read](./MEOS_Examples/02_ais_read.py) | Reads AIS records from a CSV file |
  | [03_ais_assemble](./MEOS_Examples/03_ais_assemble.py), [03_berlinmod_assemble](./MEOS_Examples/03_berlinmod_assemble.py) | Assembles instants into trips |
  | [04_ais_store](./MEOS_Examples/04_ais_store.py) | Stores AIS records in a MobilityDB database |
  | [04_ais_stream_db](./MEOS_Examples/04_ais_stream_db.py), [04_ais_stream_file](./MEOS_Examples/04_ais_stream_file.py) | Streams AIS records to a database or a file through expandable sequences |
  | [05_berlinmod_disassemble](./MEOS_Examples/05_berlinmod_disassemble.py) | Disassembles trips into instants |
  | [06_berlinmod_clip](./MEOS_Examples/06_berlinmod_clip.py) | Clips trips to the communes of Brussels |
  | [07_berlinmod_tile](./MEOS_Examples/07_berlinmod_tile.py) | Splits trips and their speed by tiles |
  | [08_berlinmod_simplify](./MEOS_Examples/08_berlinmod_simplify.py) | Simplifies trips |
  | [09_berlinmod_aggregate](./MEOS_Examples/09_berlinmod_aggregate.py) | Computes the extent and the temporal count of trips |
  | [ais_transform](./MEOS_Examples/ais_transform.py), [floatspanset_agg](./MEOS_Examples/floatspanset_agg.py), [geo_inout](./MEOS_Examples/geo_inout.py) | Transforms coordinates, aggregates span sets, reads and writes geometries |
- [PyMEOS Examples](./PyMEOS_Examples)  
  Replicas of [Tutorial Programs of MEOS](https://www.libmeos.org/tutorialprograms/) using PyMEOS.
  - [Getting started](./PyMEOS_Examples/Getting_Started.ipynb): Reads a moving point, computes its
    length and its speed, moves it in time and clips it to a polygon
  - [AIS](./PyMEOS_Examples/AIS.ipynb): Contains the PyMEOS examples using AIS data 
    - [Reading from File](https://libmeos.org/tutorialprograms/meos_read_ais/)
    - [Assembling Trips](https://libmeos.org/tutorialprograms/meos_assemble_ais/)
    - [Storing in MobilityDB](https://libmeos.org/tutorialprograms/meos_store_ais/)
  - [BerlinMOD](./PyMEOS_Examples/BerlinMOD.ipynb): Contains the PyMEOS examples using BerlinMOD data
    - [Disassembling Trips](https://libmeos.org/tutorialprograms/meos_disassemble_berlinmod/)
    - [Clipping Trips to Geometries](https://libmeos.org/tutorialprograms/meos_clip_berlinmod/)
    - [Tiling Trips](https://libmeos.org/tutorialprograms/meos_tile_berlinmod/)
    - [Simplifying Trips](https://libmeos.org/tutorialprograms/meos_simplify_berlinmod/)
    - [Temporal Aggregation of Trips](https://libmeos.org/tutorialprograms/meos_aggregate_berlinmod/)
  - [Polars × TemporalParquet](./PyMEOS_Examples/Polars_TemporalParquet.py): zero-copy
    round-trip between PyMEOS' `pymeos.io` data-lake layer and the
    [Polars](https://pola.rs/) DataFrame engine. Writes a temporal-point
    dataset to TemporalParquet (opaque MEOS-WKB payload + native-scalar
    sidecar columns + self-describing `temporal` footer), reads it back
    both with PyMEOS (full object reconstruction) and with Polars (via
    `pl.from_arrow`, native primitives + sidecar-driven row-group
    pruning). Its first lines state how to install PyMEOS from its
    master branch.
- [MovingPandas](./MovingPandas):  
  Replicas of [MovingPandas examples](https://github.com/anitagraser/movingpandas-examples) using PyMEOS. (WIP)

## Installation

The notebooks run on the master branch of [PyMEOS](https://github.com/MobilityDB/PyMEOS), whose
version is 1.4. Its library MEOS comes in the wheels that
[PyMEOS-CFFI](https://github.com/MobilityDB/PyMEOS-CFFI) builds for each commit of its master branch,
so nothing is compiled. The [GitHub CLI](https://cli.github.com/), logged in with `gh auth login`,
downloads them:

```console
run=$(gh run list --repo MobilityDB/PyMEOS-CFFI --workflow build_wheels.yml --branch master \
  --status success --limit 1 --json databaseId --jq '.[0].databaseId')
gh run download $run --repo MobilityDB/PyMEOS-CFFI --name pymeos_cffi-wheels-ubuntu-latest --dir wheels
```

The wheels of the other systems are `pymeos_cffi-wheels-macos-15` (Apple silicon),
`pymeos_cffi-wheels-macos-15-intel` and `pymeos_cffi-wheels-windows-latest`.

The two folders of notebooks each have a `requirements.txt` with the packages these import. In a virtual environment:

```console
pip install jupyterlab --find-links wheels -r PyMEOS_Examples/requirements.txt -r MovingPandas/requirements.txt
```

The programs of `MEOS_Examples` read the data of MobilityDB, so they run from its folder
`meos/examples`. The two that store their data in a database, `04_ais_store` and `04_ais_stream_db`,
also need `pip install "psycopg[binary]"` and take the connection string as argument:

```console
git clone --depth 1 https://github.com/MobilityDB/MobilityDB
cd MobilityDB/meos/examples
python <path to this repository>/MEOS_Examples/02_ais_read.py
```

[`tools/compare_examples.py`](./tools/compare_examples.py) builds each C program, runs it beside its
port and fails when the two print or write anything different. It runs on every pull request and every
day, on the master branches of MobilityDB, PyMEOS-CFFI and PyMEOS.
