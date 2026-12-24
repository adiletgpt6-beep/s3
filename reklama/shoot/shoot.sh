#!/bin/bash
# the pages of the invitation in every language, three languages at a time -> ../scr/<lang>/NNNN.jpg
# needs the filming copy of the site (site.patch) on http://localhost:4340 : npx serve -l 4340 out
cd "$(dirname "$0")"; AD="$(cd .. && pwd)"; mkdir -p "$AD/log"
printf '%s\n' ru ky kk uz tr en | xargs -P 3 -I{} sh -c "node screens.cjs out=$AD/scr/{} win=0.2:3.8,21.4:23.8,33.2:34.6,37.2:39.8,52.5:54.1,69.2:72.8 every=2 lang={} dsf=2 css=clean.css > $AD/log/scr-{}.txt 2>&1"
