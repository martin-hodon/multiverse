#!/bin/bash
# shot.sh VIEWS NAME [DRESS-JSON] : cshot.py renders of one species into the scratch folder (one browser at a time)
O=/home/martin/store/apps/multiverse/temp/shots/species/exoticbirds
mkdir -p $O; V=$1; N=$2; D=$3
cd /home/martin/store/apps/multiverse
if [ -n "$D" ]; then timeout 600 python3 tools/creaturegen/dozen/cshot.py creatures/birds/$N ${N}_$4 $O $V --dress "$D" 2>&1 | grep -iv "^  shot\|js ->" | tail -6
else timeout 600 python3 tools/creaturegen/dozen/cshot.py creatures/birds/$N $N $O $V 2>&1 | grep -iv "^  shot\|js ->" | tail -6; fi
