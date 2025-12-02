import json
import os
import random
import boto3
import logging
import time

logger = logging.getLogger()
logger.setLevel(logging.INFO)

TABLE_NAME = os.environ['VOTES_TABLE']
SHARDS = int(os.environ.get('NUM_SHARDS', 5))
dynamodb = boto3.client('dynamodb')

def lambda_handler(event, context):
    # If event came from SQS, it has 'Records'
    records = event.get('Records')
    
    # If direct invocation, wrap single event as list
    if not records:
        records = [{"body": json.dumps(event)}]

    for record in records:
        try:
            body = json.loads(record['body'])
            candidate = body.get('candidate')

            if not candidate:
                logger.warning("Missing candidate in message")
                continue

            # Optional: simulate latency
            sleep_seconds = int(os.environ.get("SLEEP_TIME", "0"))
            time.sleep(sleep_seconds)

            # Pick a random shard
            shard = random.randint(0, SHARDS - 1)

            dynamodb.update_item(
                TableName=TABLE_NAME,
                Key={
                    "candidate": {"S": candidate},
                    "shard": {"N": str(shard)}
                },
                UpdateExpression="ADD votes :inc",
                ExpressionAttributeValues={":inc": {"N": "1"}}
            )

            logger.info(f"Vote recorded for {candidate} on shard {shard}")

        except Exception as e:
            logger.error(f"Error processing vote: {str(e)}")
            raise e  # ensures SQS retries if Lambda fails
