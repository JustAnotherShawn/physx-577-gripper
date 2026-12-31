#!/bin/sh
# Regenerates every table from the supplied inputs. Python 3 standard library only, no engine.
# usage: sh run_all.sh [folder holding inputs.json, A-start.txt, B-start.txt]   (default ../inputs_unchanged)
# About 10 minutes with 8 parallel jobs (JOBS=n to change).
set -e
cd "$(dirname "$0")"
IN="${1:-../inputs_unchanged}"
cp "$IN/inputs.json" inputs.json
mkdir -p out ../tables
python3 geometry.py "$IN" > ../tables/geometry_output.txt
python3 hand_calc.py inputs.json > ../tables/hand_calc_output.txt
xargs -P "${JOBS:-8}" -L 1 python3 run_case.py < jobs.txt > out/batch.log
python3 sens_A.py inputs.json > ../tables/sensitivity_A.txt
python3 make_tables.py inputs.json out ../tables
python3 sens_tables.py out ../tables > /dev/null
mv ../tables/checkpoints_reference.csv ../tables/checkpoints_discrete_4ms.csv ..
echo "done: tables in ../tables, checkpoint files one level up"
