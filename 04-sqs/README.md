# Introducing SQS for Asynchronous Processing

**Problem:** Synchronous architecture (API Gateway → Lambda → DynamoDB) fails under high load, has no buffering, and Lambda/DynamoDB failures are immediately user-facing.

## Solution: Decouple Using SQS

**Architecture:**  
![alt text](image.png)

**How it Works:**

1. **VoteReceiverLambda**  
   - Receives user requests via API Gateway  
   - Pushes message to SQS immediately  
   - Responds to user instantly → avoids blocking or timeouts

2. **SQS Queue**  
   - Buffers incoming requests  
   - Smooths traffic spikes → prevents DynamoDB overload  
   - Provides durability → messages remain until successfully processed  
   - Retries failed messages automatically  
   - Dead Letter Queue (DLQ) captures messages failing multiple times

3. **VoteProcessorLambda**  
   - Triggered asynchronously by SQS  
   - Processes messages → writes to DynamoDB  
   - Handles retries automatically if processing fails  

## Benefits

- **Decoupling:** Frontend API is separate from backend processing  
- **Handles Bursts:** SQS absorbs sudden spikes → Lambda/DynamoDB process at manageable rate  
- **Automatic Retries:** Failed processing automatically retried by SQS  
- **Durability:** Messages aren’t lost, even if Lambda or DynamoDB fails temporarily  
- **Improved User Experience:** API responds immediately → no user-facing errors  


## Testing
1. DelaySeconds
Delivery Delay means:
“Even after sending a message to SQS, the queue will NOT make it visible to any consumer for X seconds.”
   - Set that to 30 seconds
       Vote count is not increasing
   - Set that to 5 minutes

2. Receive Wait Time
 - SQS long polling is designed for CUSTOM consumers
(EC2, ECS, Fargate, On-prem, Python scripts, Java services, etc.)
NOT for Lambda.
- Lambda ALWAYS uses long polling internally (up to 20 seconds)
You cannot change it.

- Your Receive Wait Time setting in the SQS queue is ignored
   Even if you configure:
    ReceiveMessageWaitTimeSeconds = 20
    or
    Short polling (0 seconds)


3. Visibility Timeout
Set this value 0 then you will see duplicate message processed and vote increases by 4

## Summary

By introducing **SQS and two Lambda functions**, we:

- Convert synchronous workflow to **asynchronous**  
- Eliminate immediate failures for the user  
- Smooth traffic to backend services  
- Gain automatic retries and durable message handling  
