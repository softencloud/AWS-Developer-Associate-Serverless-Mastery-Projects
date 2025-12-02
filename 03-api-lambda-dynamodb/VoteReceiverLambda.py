import json
import os
import random
import boto3
import logging
import time

logger = logging.getLogger()
logger.setLevel(logging.INFO)

# Environment variables
TABLE_NAME = os.environ['VOTES_TABLE']
SHARDS = int(os.environ.get('NUM_SHARDS', 5))
SLEEP_SECONDS = int(os.environ.get('SLEEP_TIME', '0'))

# DynamoDB client
dynamodb = boto3.client('dynamodb')


def response(status_code, body):
    return {
        "statusCode": status_code,
        "headers": {
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Headers": "Content-Type,Authorization",
            "Access-Control-Allow-Methods": "OPTIONS,GET,POST"
        },
        "body": json.dumps(body)
    }


def lambda_handler(event, context):
    method = event.get('httpMethod', '')
    path = event.get('path', '')

    # Preflight CORS
    if method == "OPTIONS":
        return response(200, {"message": "CORS preflight successful"})

    # --------------------------
    # /vote - synchronous DynamoDB write
    # --------------------------
    if path == '/vote' and method == 'POST':
        try:
            logger.info(f"Direct Update on DynamoDB")
            body = json.loads(event.get('body', '{}'))
            candidate = body.get('candidate')

            if not candidate:
                return response(400, {"message": "Missing candidate"})

            # Optional: simulate latency
            if SLEEP_SECONDS > 0:
                time.sleep(SLEEP_SECONDS)

            # Pick a random shard for the vote
            shard = random.randint(0, SHARDS - 1)

            # Update DynamoDB
            dynamodb.update_item(
                TableName=TABLE_NAME,
                Key={
                    "candidate": {"S": candidate},
                    "shard": {"N": str(shard)}
                },
                UpdateExpression="ADD votes :inc",
                ExpressionAttributeValues={":inc": {"N": "1"}}
            )

            logger.info(f"Votes recorded for {candidate} on shard {shard}")
            return response(200, {"message": f"Vote recorded for {candidate}"})

        except Exception as e:
            logger.error(f"Error recording vote: {str(e)}")
            return response(500, {"message": "Error recording vote"})

    # --------------------------
    # /results - synchronous read from DynamoDB
    # --------------------------
    elif path == '/results' and method == 'GET':
        try:
            result = dynamodb.scan(TableName=TABLE_NAME)
            results = {}
            for item in result.get('Items', []):
                candidate = item['candidate']['S']
                votes = int(item.get('votes', {'N': '0'})['N'])
                results[candidate] = results.get(candidate, 0) + votes

            logger.info(f"Vote results: {results}")
            return response(200, results)
        except Exception as e:
            logger.error(f"Error fetching results: {str(e)}")
            return response(500, {"message": "Error fetching results"})

    # --------------------------
    # Unknown path
    # --------------------------
    return response(404, {"message": "Not found"})
