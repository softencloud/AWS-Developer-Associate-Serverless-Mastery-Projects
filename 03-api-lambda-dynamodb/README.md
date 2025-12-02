# Building an Interactive Serverless Application on AWS  
## From Static Website (S3 + CloudFront) → Full Backend (API Gateway + Lambda + DynamoDB)

---

#  1. Background: Static Website on S3 + CloudFront

We successfully hosted a static website using:

- **Amazon S3** → static HTML, CSS, JS  
- **Amazon CloudFront** → HTTPS, CDN, caching, security

### ✔ Users can view content  
### ✖ Users cannot interact  
Because:

- Static pages cannot run backend logic  
- Button clicks (e.g., “Vote for Alice”) do nothing  
- No database exists  
- No server-side code exists  

**Conclusion:**  
To support real user actions (e.g., voting), we need backend processing.

---

# 2. Add Serverless Backend

To make the website interactive, we introduce 3 AWS serverless services:

## API Gateway  
- Entry point for all HTTPS requests  
- Validates, throttles, authenticates, routes traffic  

## Lambda  
- Executes backend logic  
- Example: Process a vote  
- Integrates directly with API Gateway and DynamoDB  

## DynamoDB  
- Stores votes  
- Tracks user activity  
- Real-time, serverless NoSQL database  


![alt text](image-1.png)


This enables:

- Real-time voting  
- Ability to store results  
- Reliable scaling  
- Backend logic without servers  

---

# Demo Overview

We will demonstrate **three major areas**:

- **API Gateway testing, Usgae Plan, API Keys & throttling**
- **Lambda concurrency, throttling, cold starts**
- **DynamoDB partition limits & throttling**


# 4. Demo 1 — API Gateway Testing Scenarios

1. **Throttling Test (Burst / Rate = 1)**


```
./scripts/api_gateway.sh
```

2. **Usage Plan & API Keys**

Steps:
 1. Enable **API Key Required** 
 2. Deploy API\
 3. Test without key → **403 Forbidden** 
 4. Test with API Key

```
curl -X GET https://xptdycklzf.execute-api.us-east-1.amazonaws.com/prod/results -H "x-api-key: YOUR_KEY"

curl -X POST "https://xptdycklzf.execute-api.us-east-1.amazonaws.com/prod/vote" \
  -H "Content-Type: application/json" \
  -d '{"candidate":"Bob"}'

  curl -X POST "https://xptdycklzf.execute-api.us-east-1.amazonaws.com/prod/vote" \
  -H "Content-Type: application/json" \
  -H "x-api-key: 8ZH6EOfo008wimweDQcpKaQFM1rP6UpeaGE29ykS" \
  -d '{"candidate":"Bob"}'


```

3.  **Rate Limiting**

-   Add usage plan → hit limit →\
    `{"message":"Limit Exceeded"}`

4.  **Canary Deployment**

-   Created 100% canary
-   Remove API Key after tests


## 3. Lambda Testing

### **a. Reserved Concurrency**

### **b. Cold Starts**

-   First request = slow
-   Subsequent requests = fast

### **c. Provisioned Concurrency**

### **d. Lambda versions & Alias**

Steps: 
1. Publish Lambda **version** 
2. Create **alias** 

### **e. Simulating Failure**

Add sleep:

``` python
import time
time.sleep(5)
```

-   API Gateway → **502 Gateway Timeout**\
-   Show Integration Latency
-   Because synchronous invocation waits for Lambda

------------------------------------------------------------------------

## 4. DynamoDB Testing

### **a. Throughput**

-   Start with:
    -   **RCU = 2**
    -   **WCU = 2**
    -   **Partitions = 5** → works fine

### **b. Reduce Partitions**

-   Set **Partitions = 1**

Test impact: - Writes fail\
- `ProvisionedThroughputExceededException`\
- Metrics: - **WriteThrottleEvents** -
**WriteProvisionedThroughputExceeded**

### **c. High-Traffic Scenario**

If **1000 users vote in 1 second**: - Lambda → throttled - DynamoDB →
throttled - API Gateway → timeouts returned to users

### **d. Hot Partitions**

If all votes go to same key: - Single partition overloaded
- Causes cascading failures

### API Gateway – Key Features
- Max Integration Timeout: 29 seconds for Lambda (can’t increase).

- Default Throttling: 10,000 requests per second (soft limit).

- Can set Usage Plans: Rate (req/sec) + Burst.

- API Keys: Can restrict access; missing/invalid → 403 Forbidden.

- Supports Caching: Reduces backend load (TTL-based).

- Latency Monitoring: “IntegrationLatency” and “Latency” CloudWatch metrics.

### Lambda – Key Features

- Default Timeout: 3 seconds (max 15 minutes).

- Concurrency: Can set Reserved Concurrency (limits max parallel executions).

- CPU Scaling: CPU increases automatically with allocated memory.

- Temporary Storage: /tmp directory with 10 GB available (can be used for caching, temp files).

- Cold Starts: First invocation slow; subsequent invocations faster.

- Provisioned Concurrency: Eliminates cold starts.

- Sync vs Async Invocation:

   - Sync → API Gateway waits; errors visible immediately.

   - Async → Retries and Dead Letter Queue (DLQ) supported.

##  6 Problems With Synchronous Architecture (No SQS)

CloudFront → API Gateway → Lambda → DynamoDB

## Key Problems

- **Lambda failure = user-facing failure**  
  API request fails immediately; user must retry manually.

- **Concurrency limits cause throttling**  
  If too many users vote at the same time, Lambda hits reserved concurrency → API returns 500/429.

- **Cold starts increase latency**  
  First invocation is slow; API Gateway can time out (29s limit).

- **DynamoDB throttling**  
  High write bursts → ProvisionedThroughputExceededException → Lambda fails → user sees error.

- **No buffering for traffic spikes**  
  All requests must be processed instantly; bursts overwhelm Lambda & DynamoDB.

- **No automatic retries**  
  Any failure requires manual retry by the user.

- **User waits for entire end-to-end flow**  
  If any part is slow (Lambda or DynamoDB), user experiences delays.

## Summary
Synchronous architecture is fragile, fails under load, has no buffering, and causes user-visible errors 

## 7. Conclusion

This demo shows how even a simple serverless app can hit real
production-like issues:

-   API throttling\
-   Lambda concurrency limits\
-   DynamoDB hot partitions\
-   Cold starts and timeouts

