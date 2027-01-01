#!/bin/bash
# shot.sh VIEWS NAME [--dress JSON] : cshot.py renders of one species into the scratch folder (one browser at a time)
O=/home/martin/store/apps/multiverse/temp/shots/species/waterbirds
mkdir -p $O; V=$1; N=$2; shift 2
cd /home/martin/store/apps/multiverse
timeout 600 python3 tools/creaturegen/dozen/cshot.py creatures/birds/$N $N${TAG:-} $O $V "$@" 2>&1 | grep -v "^  shot"
