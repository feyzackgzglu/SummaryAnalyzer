#!/bin/bash
echo "Testing API..."
curl -X POST http://127.0.0.1:5000/analyze \
     -H "Content-Type: application/json" \
     -d '{"summary": "Bu bir test özetidir. Biraz daha uzun olması gerekiyor ki sistem kabul etsin."}'
echo "\nDone."
