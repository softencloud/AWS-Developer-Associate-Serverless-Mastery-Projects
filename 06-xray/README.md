# AWS X-Ray Overview

AWS X-Ray helps developers analyze and debug distributed applications, especially microservices or serverless architectures.  
It traces requests as they move through different services and components, allowing you to identify bottlenecks, errors, or performance issues.

**Common Use Cases:**
- Troubleshoot performance bottlenecks
- Trace requests through APIs, Lambda, EC2, DynamoDB, etc.
- Analyze application latency
- View call maps and dependencies

---

## 🔹 Key Concepts in AWS X-Ray

### 1. Trace
- A trace is the complete path of a request as it travels through your application.
- Each request to your app (API call, Lambda invocation, etc.) generates one trace.
- A trace can include multiple segments and subsegments.

**Exam Tip:** A trace = full end-to-end journey of one request.

---

### 2. Segment
- A segment represents one component or service in the trace.
- Example: API Gateway segment, Lambda segment, DynamoDB segment.
- Each segment records:
  - Start and end time
  - HTTP request details
  - Errors, throttling, or exceptions

**Exam Tip:** Segment = one piece of the trace for a single AWS service or app component.

---

### 3. Subsegment
- Breaks down what happens inside a segment.
- Example: Inside a Lambda → subsegment for DynamoDB query or external API call.
- Subsegments provide fine-grained timing and details.

**Exam Tip:** Use subsegments to get deeper insight into internal calls or downstream services.

---

### 4. Annotations
- Key-value pairs added to segments or subsegments.
- Used for filtering and grouping traces in X-Ray console.
- Example: `xray_recorder.put_annotation("UserType", "Premium")`

**Exam Tip:** Annotations = indexed, searchable attributes for filtering traces.

---

### 5. Metadata
- Additional information attached to segments/subsegments.
- Not indexed or searchable, used for debugging context.
- Example: `xray_recorder.put_metadata("RequestBody", request_data)`

**Exam Tip:** Metadata = detailed data for debugging (not searchable).

---

### 6. Sampling
- X-Ray does not trace every request to reduce cost and overhead.
- Uses sampling rules to decide which requests to record.
- Example: “Record 1 out of every 100 requests.”

**Exam Tip:** Sampling balances cost and performance; SDK applies rules automatically.

---

### 7. Service Map
- Visual representation of traced application.
- Shows:
  - Connected services (API Gateway, Lambda, DynamoDB, etc.)
  - Average latency
  - Error rates
- Click nodes to see trace summaries and performance metrics.

**Exam Tip:** Service map = helps visualize dependencies and latency.

---

### 8. X-Ray Daemon / Agent
- Background process collecting trace data and sending to X-Ray.
- Runs:
  - On EC2 (daemon)
  - Lambda (automatic)
  - ECS / EKS containers
- Buffers data locally and sends in batches.

**Exam Tip:** Lambda integrates automatically; EC2/ECS requires daemon.

---

### 9. Integration Examples

| AWS Service | Integration Behavior |
|------------|-------------------|
| Lambda | Native integration (enable tracing in Lambda console) |
| API Gateway | Pass trace headers downstream |
| ECS / EC2 | Requires X-Ray Daemon/agent |
| DynamoDB / S3 / SNS / SQS | Captured via SDK instrumentation |

**Exam Tip:** Know which services support tracing natively (Lambda, API Gateway) vs SDK/daemon required.

---

### 10. X-Ray SDK
- Available in Node.js, Python, Java, Go, .NET etc.
- Instrument your code: capture subsegments, annotations, and metadata.
- Python Example:
```python
from aws_xray_sdk.core import xray_recorder
xray_recorder.begin_subsegment('query-dynamo')
# your code here
xray_recorder.end_subsegment()
