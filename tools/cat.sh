#!/bin/bash
# $1 = category name, outputs titles (ns 0)
cat="$1"; cont=""
while :; do
  r=$(curl -s -A "Mozilla/5.0 (guide-builder)" --get "https://mysingingmonsters.fandom.com/api.php" \
    --data-urlencode "action=query" --data-urlencode "list=categorymembers" \
    --data-urlencode "cmtitle=Category:$cat" --data-urlencode "cmlimit=500" \
    --data-urlencode "cmnamespace=0" --data-urlencode "format=json" ${cont:+--data-urlencode "cmcontinue=$cont"})
  echo "$r" | jq -r '.query.categorymembers[].title'
  cont=$(echo "$r" | jq -r '.continue.cmcontinue // empty')
  [ -z "$cont" ] && break
done
