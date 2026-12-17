# Real-time scoring runs on the user's device; AWS only runs always-free services

Real-time pose inference runs in the user's browser on their own phone, and the AWS backend only stores Attempts and re-scores uploaded Attempt Clips on CPU. AWS free tier has no GPU, and accounts created after 15 July 2025 get a 6-month credit-based Free plan that closes the account when it ends, so a portfolio demo that must stay live cannot depend on an always-on EC2 instance. The backend is therefore limited to pay-per-use services with always-free allowances (Lambda, API Gateway, Cognito, S3 + CloudFront, plus Neon Postgres outside AWS — see ADR 0004), and the in-browser model has to be small enough for a mid-range phone. To stay live past month 6 the account is upgraded to the Paid plan, where this design costs about $0–1/month at demo traffic.

## Considered Options

- **Stream video to an EC2 instance over WebRTC**: rejected; a free-tier CPU instance lags with a few concurrent users and spends credits that end the account early.
- **Upload a clip and score it in batch only**: rejected as the main path because real-time counting is a primary goal; kept as the re-scoring path.

## Consequences

- The model that runs live is constrained by phone browser performance, not by AWS.
- Server-side re-scoring of Attempt Clips must fit Lambda's limits on memory, package size and run time.
