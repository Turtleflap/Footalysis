#!/bin/bash
# Submit the night:   bash hpc/night.sh
#   1. clips with the standard model, right away, so there is something to show this evening
#   2. training until 12:00 on 1 January, then the clips again in the same job, with the trained model if it is better
set -e; cd "$(dirname "$0")/.."; . hpc/where.sh; mkdir -p logs; id() { grep -o '<[0-9]*>' | head -1 | tr -d '<>'; }
A=$(bsub < hpc/clips.bsub | id); B=$(bsub < hpc/train.bsub | id)
echo "first clips: job $A   training and final clips: job $B"; echo "follow with:  bstat     and     tail -f logs/train_$B.out"
