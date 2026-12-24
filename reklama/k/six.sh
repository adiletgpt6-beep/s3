#!/bin/bash
# six.sh [languages] : all versions of the ad, one after another; what is common to them is counted once
cd "$(dirname "$0")/.."; for l in ${@:-ru ky kk uz tr en}; do s=$(date +%s); PRE=1 P=${P:-slow} Q=${Q:-20} k/cut.sh out/S3-reklama-$l.mp4 $l 1080 ps 4 > log/six-$l.txt 2>&1; echo "$l $(( $(date +%s)-s )) s" >> log/six.txt; done; echo ALL >> log/six.txt
