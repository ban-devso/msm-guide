#!/bin/bash
curl -s -A "Mozilla/5.0 (guide-builder)" --get "https://mysingingmonsters.fandom.com/api.php" --data-urlencode "action=query" --data-urlencode "prop=revisions" --data-urlencode "rvprop=content" --data-urlencode "rvslots=main" --data-urlencode "titles=$1" --data-urlencode "format=json" --data-urlencode "formatversion=2" | jq -r '.query.pages[0].revisions[0].slots.main.content'
