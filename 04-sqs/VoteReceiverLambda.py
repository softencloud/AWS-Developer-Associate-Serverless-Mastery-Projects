import json
import os
import boto3
import logging

logger = logging.getLogger()
logger.setLevel(logging.INFO)

SQS_QUEUE_URL = os.environ['VOTE_QUEUE_URL']
VOTES_TABLE = os.environ.get('VOTES_TABLE', '')

sqs = boto3.client('sqs')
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
    path = event.get('path', '')
    method = event.get('httpMethod', '')

    # Preflight CORS
    if method == "OPTIONS":
        return response(200, {"message": "CORS preflight successful"})

    # --------------------------
    # /vote - async via SQS
    # --------------------------
    if path == '/vote' and method == 'POST':
        body = json.loads(event.get('body', '{}'))
        candidate = body.get('candidate')

        if not candidate:
            return response(400, {"message": "Missing candidate"})

        try:
            sqs.send_message(
                QueueUrl=SQS_QUEUE_URL,
                MessageBody=json.dumps({"candidate": candidate})
            )
            logger.info(f"Vote for {candidate} queued successfully")
            return response(200, {"message": f"Vote for {candidate} queued successfully"})
        except Exception as e:
            logger.error(f"Error sending vote to SQS: {str(e)}")
            return response(500, {"message": "Error queuing vote"})

    # --------------------------
    # /results - sync from DynamoDB
    # --------------------------
    elif path == '/results' and method == 'GET':
        if not VOTES_TABLE:
            return response(500, {"message": "VOTES_TABLE env variable not set"})

        try:
            result = dynamodb.scan(TableName=VOTES_TABLE)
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
