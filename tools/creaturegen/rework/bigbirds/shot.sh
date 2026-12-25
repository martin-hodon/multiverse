#!/bin/bash
# shot.sh VIEWS NAME... : cshot.py renders of each species into the scratch folder (one browser at a time)
O=/tmp/claude-1000/-home-martin-store-apps-multiverse/f1a44e89-f94a-4575-b194-571b4be2af73/scratchpad/rework/bigbirds
mkdir -p $O; V=$1; shift
cd /home/martin/store/apps/multiverse
for n in "$@"; do timeout 600 python3 tools/creaturegen/dozen/cshot.py creatures/birds/$n $n $O $V 2>&1 | grep -i "error\|js ->" | head -3; done
