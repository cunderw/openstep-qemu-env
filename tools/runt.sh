#!/bin/sh
# runt.sh SECS CMD...: run CMD, kill it after SECS seconds; print rc.
s=$1; shift
"$@" &
p=$!
( sleep $s; kill -9 $p ) >/dev/null 2>&1 </dev/null &
w=$!
wait $p; r=$?
kill $w >/dev/null 2>&1
echo "rc=$r"
