#!/bin/bash
# run remaining jobs, keeping <= 4 of mine running
cd "/mnt/c/Projects/Neuron TinyTapeout"
while read -r args; do
  until [ $(pgrep -fc "work/l3d1/job.sh") -lt 4 ]; do sleep 15; done
  (work/l3d1/job.sh $args &); sleep 3
done <<'J'
after 10000 0
after 10000 3
after 100 0
after 100 3
h1 10000 3
h1 100 3
h1 10000 0
h1 1000 3
after 1000 3
J
until [ $(pgrep -fc "work/l3d1/job.sh") -eq 0 ]; do sleep 15; done
echo ALLDONE
