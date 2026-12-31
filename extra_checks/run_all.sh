#!/bin/bash
# rerun every check against the final notebook, 5 at a time
cd "$(dirname "$0")"; mkdir -p rerun
ls job*.py | grep -v -e jobZ1_ -e jobZ4 -e jobZ5 -e jobZ6 -e jobZ7 -e jobZ8 -e jobZ9 -e jobZ10 | xargs -P 5 -I{} bash -c 'n=$(basename {} .py); python -I -X utf8 {} 2>&1 | grep -v Warn > rerun/results_${n#job}.txt; echo "finished $n $(date +%H:%M)"'
# jobZ1 takes a seed range [lo, hi): seeds 200-249 in five blocks of ten
printf '%s\n' 200 210 220 230 240 | xargs -P 5 -I{} bash -c 'python -I -X utf8 jobZ1_50seeds.py {} $(({}+10)) 2>&1 | grep -v Warn > rerun/results_Z1_seeds_{}.txt; echo "finished jobZ1 {} $(date +%H:%M)"'
# jobZ4 / Z4b (detection calibration bench) take a noise kind
for k in white AR=0.5 AR=0.9 t3; do echo "jobZ4_calib_bench.py $k results_Z4_calib_bench_${k/=/}.txt"; echo "jobZ4b_calib_shrink.py $k results_Z4b_calib_shrink_${k/=/}.txt"; done |
  xargs -P 5 -L 1 bash -c 'python -I -X utf8 $0 $1 2>&1 | grep -v Warn > rerun/$2; echo "finished $0 $1 $(date +%H:%M)"'
# jobZ5 (full pipeline with a chosen detection): design seeds, hold-out seeds 300-319 old and new, 70 white-noise hold-out seeds new
H=$(seq -s ' ' 300 319)
{ for k in white AR=0.5 AR=0.9 t3; do n=${k/=/}
    echo "results_Z5_design_new_$n.txt $k med3 dv 42 1 2 3 4 5"
    echo "results_Z5_holdout300_old_$n.txt $k none emp $H"
    echo "results_Z5_holdout300_new_$n.txt $k med3 dv $H"; done
  echo "results_Z5_white70_new_a.txt white med3 dv $(seq -s ' ' 100 119) $(seq -s ' ' 200 214)"
  echo "results_Z5_white70_new_b.txt white med3 dv $(seq -s ' ' 215 249)"; } |
  xargs -P 5 -L 1 bash -c 'out=$0; python -I -X utf8 jobZ5_calib_full.py "$@" 2>&1 | grep -v Warn > rerun/$out; echo "finished $out $(date +%H:%M)"'
# jobZ6: fresh no-step runs, and where the remaining hold-out false events fall
for m in where flat; do for k in white AR=0.5 AR=0.9 t3; do echo "$m $k results_Z6_${m}_${k/=/}.txt"; done; done |
  xargs -P 5 -L 1 bash -c 'python -I -X utf8 jobZ6_calib_claims.py $0 $1 > rerun/$2 2>&1; echo "finished jobZ6 $0 $1 $(date +%H:%M)"'
# jobZ7: graph learned without the steps it is used on (design seeds, then hold-out seeds)
{ echo "results_Z7_split_design.txt 42 1 2 3 4 5"; echo "results_Z7_split_200.txt $(seq -s ' ' 200 209)"; } |
  xargs -P 2 -L 1 bash -c 'out=$0; python -I -X utf8 jobZ7_graph_split.py "$@" 2>/dev/null > rerun/$out; echo "finished $out $(date +%H:%M)"'
# jobZ8: one faulty sensor, in normal operation and during the simulation
{ echo "results_Z8_sensor_flat.txt flat $(seq -s ' ' 400 409)"; echo "results_Z8_sensor_run_a.txt run $(seq -s ' ' 400 404)"; echo "results_Z8_sensor_run_b.txt run $(seq -s ' ' 405 409)"; } |
  xargs -P 3 -L 1 bash -c 'out=$0; python -I -X utf8 jobZ8_sensor_faults.py "$@" 2>&1 | grep -v Warn > rerun/$out; echo "finished $out $(date +%H:%M)"'
# jobZ9: optional alarm for single sensors: design seeds, frozen settings on hold-out seeds, other noise types
{ for n in 20 30 60; do echo "results_Z9_design_$n.txt design $n"; done; for n in 20 60 120; do echo "results_Z9_design2_$n.txt design2 $n"; done
  echo "results_Z9_test_a.txt test 410 411 412"; echo "results_Z9_test_b.txt test 413 414 415"; echo "results_Z9_test_c.txt test 416 417 418 419"
  for k in AR0.5 AR0.9 t3; do echo "results_Z9_noise_$k.txt noise $k 410 411 412 413 414"; done; } |
  xargs -P 4 -L 1 bash -c 'out=$0; python -I -X utf8 jobZ9_sensor_alarm.py "$@" 2>&1 | grep -v Warn > rerun/$out; echo "finished $out $(date +%H:%M)"'
# jobZ10: the hold-out test broken down by step and edge, five blocks of ten seeds
printf '%s\n' 200 210 220 230 240 | xargs -P 5 -I{} bash -c 'python -I -X utf8 jobZ10_per_step.py {} $(({}+10)) 2>&1 | grep -v Warn > rerun/results_Z10_per_step_{}.txt; echo "finished jobZ10 {} $(date +%H:%M)"'
# jobZ11: noise only, needs no plant data
printf '%s\n' '0 5' '5 10' '10 15' '15 20' '1000 1005' '1005 1010' | xargs -P 5 -L 1 bash -c 'python -I -X utf8 jobZ11_noise_only.py $0 $1 > rerun/z11_$0.txt'
(cd rerun && cat z11_0.txt z11_5.txt z11_10.txt z11_15.txt z11_1000.txt z11_1005.txt > results_Z11_noise_only.txt && rm z11_*.txt)
echo ALL DONE
