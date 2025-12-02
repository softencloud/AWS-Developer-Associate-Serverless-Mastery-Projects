#!/bin/bash

API_URL="https://xptdycklzf.execute-api.us-east-1.amazonaws.com/prod/vote"
CANDIDATE="Bob"
REQUEST_COUNT=50

echo "🔥 Sending $REQUEST_COUNT parallel votes for $CANDIDATE ..."
echo "============================================================"

# Temporary file to collect results
RESULTS_FILE=$(mktemp)

for ((i=1; i<=REQUEST_COUNT; i++))
do
  {
    # Use Python for high-precision timing
    start_time=$(python3 -c 'import time; print(time.time())')

    status=$(curl -s -o /dev/null -w "%{http_code}" \
      -X POST "$API_URL" \
      -H "Content-Type: application/json" \
      -d "{\"candidate\":\"$CANDIDATE\"}")

    end_time=$(python3 -c 'import time; print(time.time())')
    duration_ms=$(python3 -c "print(int((${end_time}-${start_time})*1000))")

    if [ "$status" -eq 200 ]; then
      echo "SUCCESS $i ${duration_ms}" >> "$RESULTS_FILE"
      echo -e "✅ Vote #$i - Status: 200 (Success) - ${duration_ms}ms"
    elif [ "$status" -eq 429 ]; then
      echo "THROTTLED $i ${duration_ms}" >> "$RESULTS_FILE"
      echo -e "⛔ Vote #$i - Status: 429 (Throttled) - ${duration_ms}ms"
    else
      echo "OTHER $i ${duration_ms}" >> "$RESULTS_FILE"
      echo -e "⚠️ Vote #$i - Status: $status (Other) - ${duration_ms}ms"
    fi
  } &
done

wait

# Count results
success=$(grep -c "^SUCCESS" "$RESULTS_FILE" 2>/dev/null || echo 0)
throttled=$(grep -c "^THROTTLED" "$RESULTS_FILE" 2>/dev/null || echo 0)
other=$(grep -c "^OTHER" "$RESULTS_FILE" 2>/dev/null || echo 0)

echo
echo "============================================================"
echo "📊 Summary:"
echo "✅ Success        : $success"
echo "⛔ Throttled (429): $throttled"
echo "⚠️ Other Errors   : $other"
echo "============================================================"

# Optional cleanup
