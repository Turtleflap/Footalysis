#!/bin/sh
# SkillCorner open data. Tracking files are stored with Git LFS, so they come from the media host.
set -e; mkdir -p data/raw out; R=https://raw.githubusercontent.com/SkillCorner/opendata/master/data; M=https://media.githubusercontent.com/media/SkillCorner/opendata/master/data
curl -sf $R/matches.json -o data/raw/matches.json
for i in $(python3 -c "import json;print(*[m['id'] for m in json.load(open('data/raw/matches.json'))])"); do echo $i
  curl -sf $R/matches/$i/${i}_match.json -o data/raw/m_$i.json; curl -sf $R/matches/$i/${i}_phases_of_play.csv -o data/raw/$i.csv; curl -sfL $M/matches/$i/${i}_tracking_extrapolated.jsonl -o data/raw/t_$i.jsonl; done
