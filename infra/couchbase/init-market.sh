#!/bin/sh
# Prepares Couchbase for Market Data (Phase 5, ADR-0005): a one-node cluster, the bucket "market" and the index the
# history query uses. Safe to run again: every step checks first.
# Runs with the tools of the Couchbase image (couchbase-cli, curl). Locally, with the container up:
#   Get-Content infra/couchbase/init-market.sh -Raw | docker exec -i ainvest-couchbase sh
# The same user and password go to Market Data as SPRING_COUCHBASE_USERNAME / SPRING_COUCHBASE_PASSWORD.
# Small memory quotas on purpose: the machines have 16 GB.
set -eu

HOST="${COUCHBASE_HOST:-127.0.0.1}"
USERNAME="${COUCHBASE_USERNAME:-ainvest}"
PASSWORD="${COUCHBASE_PASSWORD:-ainvest_dev_pw}"
BUCKET="${COUCHBASE_BUCKET:-market}"
CLI=/opt/couchbase/bin/couchbase-cli
CURL="$(command -v curl || echo /opt/couchbase/bin/curl)"

tries=0
until "$CURL" -s -o /dev/null "http://$HOST:8091/ui/index.html"; do
  tries=$((tries + 1))
  if [ "$tries" -gt 60 ]; then echo "Couchbase at $HOST:8091 did not answer"; exit 1; fi
  sleep 2
done

if "$CURL" -sf -o /dev/null -u "$USERNAME:$PASSWORD" "http://$HOST:8091/pools/default"; then
  echo "cluster: already set up"
else
  "$CLI" cluster-init -c "$HOST" \
    --cluster-username "$USERNAME" --cluster-password "$PASSWORD" \
    --services data,index,query \
    --cluster-ramsize 256 --cluster-index-ramsize 256 \
    --index-storage-setting default
fi

if "$CLI" bucket-list -c "$HOST" -u "$USERNAME" -p "$PASSWORD" | grep -qx "$BUCKET"; then
  echo "bucket $BUCKET: already there"
else
  "$CLI" bucket-create -c "$HOST" -u "$USERNAME" -p "$PASSWORD" \
    --bucket "$BUCKET" --bucket-type couchbase --bucket-ramsize 128 --wait
fi

# history: WHERE type = "fx" AND base = ? AND symbol = ? AND fetchedAtMs >= ? ORDER BY fetchedAtMs DESC LIMIT ?
# The query service needs a few seconds after a new bucket before it knows the keyspace, so this step is retried.
STATEMENT="CREATE INDEX idx_fx_history IF NOT EXISTS ON \`$BUCKET\`(base, symbol, fetchedAtMs DESC) WHERE type = \"fx\""
tries=0
until "$CURL" -sf -o /dev/null -u "$USERNAME:$PASSWORD" "http://$HOST:8093/query/service" \
    --data-urlencode "statement=$STATEMENT"; do
  tries=$((tries + 1))
  if [ "$tries" -gt 30 ]; then echo "index idx_fx_history could not be created"; exit 1; fi
  sleep 2
done
echo "index idx_fx_history: ready"
