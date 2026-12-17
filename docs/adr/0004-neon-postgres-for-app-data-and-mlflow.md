# Neon Postgres (via SQLAlchemy) holds app data and the MLflow registry, instead of DynamoDB

The MLflow registry has to be reachable from GitHub Actions so the eval gate can find and promote models, and a registry on the training laptop's disk can't be reached from CI. That makes a hosted Postgres necessary. Once it exists, app data (users, Attempts, Reps) goes in it too, so there is one database instead of two, and history queries are plain SQL. Neon was chosen because its free plan has no expiry and its compute scales to zero after 5 minutes idle, then wakes on the next connection, which suits a quiet portfolio demo. Lambdas connect through Neon's pooled connection string; no VPC or NAT gateway is needed.

## Considered Options

- **DynamoDB**: always-free and native to AWS, but can't host the MLflow backend store, and per-user trend queries are awkward.
- **Supabase**: free projects pause after a week of low activity, and its bundled auth and storage duplicate Cognito and S3.
- **RDS Postgres**: needs an always-on instance that drains Free plan credits.

## Consequences

- App data lives outside AWS (Neon, AWS Singapore region); the connection string is a secret in SSM/Secrets Manager.
- The first request after an idle period is slower while Neon's compute wakes up.
- SQLAlchemy keeps the models portable: moving to another Postgres host is a connection-string change.
