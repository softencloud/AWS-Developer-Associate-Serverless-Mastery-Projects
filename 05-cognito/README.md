# Video: Integrating Serverless Voting App with Amazon Cognito

## Problem Statement
- Anyone with the URL can vote — no authentication.
- Need secure access control and user identity management.

**Why Cognito?**
- User sign-up, sign-in, and access control.
- Integrates with API Gateway and Lambda.
- Supports social logins, SAML, OAuth, JWT authorization.

## Solution: Use Amazon Cognito
- **Cognito User Pool:** Manages user identities, registration, and sign-in.
- **Cognito App Client:** Generates tokens (JWT) for authenticated users.
- **API Gateway Authorizer:** Verifies JWTs and allows only authorized requests to Lambda.

**Flow:**
![alt text](image.png)

## Demo Steps

### 1. Create Cognito User Pool
- AWS Cognito → Create User Pool → Name: VotingAppUsers
- Configure sign-in: Email/Username
- MFA: Optional
- Password policy: Minimum 8 chars

### 2. Add App Client
- No client secret for SPA/web apps
- Enables generating JWT tokens

### 3. Configure API Gateway Authorizer
- API Gateway → Authorizers → Create Cognito Authorizer
- Select User Pool: VotingAppUsers
- Token source: Authorization header

### 4. Protect Endpoints
- Apply Cognito Authorizer to `/vote` and `/results` methods
- Test:
  - Without token → 401 Unauthorized
  - With valid JWT → 200 OK

### 5. Update Frontend
- Add login/signup UI using Hosted UI or Amplify Auth JS
- Get ID/Access tokens
- Send token in Authorization header for API calls

### 6. Verify
- Only authenticated users can vote/view results
- Unauthenticated users are blocked

## Key Points
- Cognito works without changing Lambda logic
- JWT tokens are short-lived; refresh using Cognito
- Roles/groups can restrict access for admin/user
- Works with serverless SPA or mobile apps
- Compatible with S3 + CloudFront static hosting
