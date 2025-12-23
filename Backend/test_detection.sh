#!/bin/bash
echo "Testing Book Detection..."
# Sinekli Bakkal short summary
SUMMARY="Rabia mahalle imamının torunudur. Kız Tevfik ile Emine'nin kızıdır. Sesi çok güzeldir, hafız olur. Peregrini adında bir İtalyan piyanistle evlenir."

curl -X POST http://127.0.0.1:5001/analyze \
     -H "Content-Type: application/json" \
     -d "{\"summary\": \"$SUMMARY\"}"
echo "\n"
