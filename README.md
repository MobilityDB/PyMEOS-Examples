# PyMEOS Examples


The examples provided are divided in two folders:
- [PyMEOS Examples](./PyMEOS_Examples)  
  Replicas of [Tutorial Programs of MEOS](https://www.libmeos.org/tutorialprograms/) using PyMEOS.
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

Each folder has a `requirements.txt` with the packages its notebooks import. In a virtual environment:

```console
pip install jupyterlab --find-links wheels -r PyMEOS_Examples/requirements.txt -r MovingPandas/requirements.txt
```
