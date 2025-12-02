#!/bin/bash

API_URL="https://xptdycklzf.execute-api.us-east-1.amazonaws.com/prod/vote"
CANDIDATE="Bob"
API_KEY="8ZH6EOfo008wimweDQcpKaQFM1rP6UpeaGE29ykS"
REQUEST_COUNT=30   # Total requests to simulate

echo "🔥 Sending $REQUEST_COUNT requests for $CANDIDATE with API Key $API_KEY..."
echo "============================================================"

# Temp file to collect results
RESULTS_FILE=$(mktemp)

for ((i=1; i<=REQUEST_COUNT; i++))
do
  {
    # High-precision timing using Python
    start_time=$(python3 -c 'import time; print(time.time())')

    # Call API with API Key
    status=$(curl -s -o /dev/null -w "%{http_code}" \
      -X POST "$API_URL" \
      -H "Content-Type: application/json" \
      -H "x-api-key: $API_KEY" \
      -d "{\"candidate\":\"$CANDIDATE\"}")
    sleep 0.6   # keep request rate < 2 RPS

    end_time=$(python3 -c 'import time; print(time.time())')
    duration_ms=$(python3 -c "print(int((${end_time}-${start_time})*1000))")

    # Log result
    if [ "$status" -eq 200 ]; then
      echo "SUCCESS $i ${duration_ms}" >> "$RESULTS_FILE"
      echo -e "✅ Vote #$i - Status: 200 (Success) - ${duration_ms}ms"
    elif [ "$status" -eq 429 ]; then
      echo "THROTTLED $i ${duration_ms}" >> "$RESULTS_FILE"
      echo -e "⛔ Vote #$i - Status: 429 (Throttled) - ${duration_ms}ms"
    elif [ "$status" -eq 403 ]; then
      echo "QUOTA $i ${duration_ms}" >> "$RESULTS_FILE"
      echo -e "⚠️ Vote #$i - Status: 403 (Quota Exceeded) - ${duration_ms}ms"
    else
      echo "OTHER $i ${duration_ms}" >> "$RESULTS_FILE"
      echo -e "❌ Vote #$i - Status: $status (Other) - ${duration_ms}ms"
    fi
  } &
done

wait

# Count results
success=$(grep -c "^SUCCESS" "$RESULTS_FILE" 2>/dev/null || echo 0)
throttled=$(grep -c "^THROTTLED" "$RESULTS_FILE" 2>/dev/null || echo 0)
quota=$(grep -c "^QUOTA" "$RESULTS_FILE" 2>/dev/null || echo 0)
other=$(grep -c "^OTHER" "$RESULTS_FILE" 2>/dev/null || echo 0)

echo
echo "============================================================"
echo "📊 Summary:"
echo "✅ Success        : $success"
echo "⛔ Throttled (429): $throttled"
echo "⚠️ Quota Exceeded (403): $quota"
echo "❌ Other Errors   : $other"
echo "============================================================"

# Cleanup
rm -f "$RESULTS_FILE"
