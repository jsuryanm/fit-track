# 📚 boto3 Notebooks - Complete boto3 Course

A comprehensive, hands-on course for learning **boto3** (plus **Mangum** for AWS Lambda) with **boto3 1.43+**.

Perfect for **mixed-level classes** with beginners and intermediate students!

## 🎯 What You'll Learn

This course teaches you how to talk to AWS from Python, and how to test that code without an AWS account, from scratch:

1. ✅ **Introduction & Fundamentals** - sessions, clients vs resources, the credentials chain
2. ✅ **S3 Objects** - buckets, keys, put/get/list/delete, file transfers
3. ✅ **S3 Presigned URLs** - temporary download and upload links, signed offline
4. ✅ **Pagination & Waiters** - reading every page and waiting for resources to be ready
5. ✅ **Error Handling & Retries** - `ClientError` codes, retry modes, timeouts
6. ✅ **DynamoDB Basics** - items, keys, queries, conditions and type conversion
7. ✅ **SQS & SNS Messaging** - queues, topics, batches and fan-out
8. ✅ **Testing with Stubber** - stubbing responses, errors and parameters in pytest-style tests
9. ✅ **Lambda & Mangum Project** - a FastAPI app on Lambda, invoked with a synthetic API Gateway event
10. ✅ **Production & Best Practices** - IAM least privilege, config, timeouts, client reuse

---

## 📖 Course Structure

### 10 Progressive Notebooks

| Notebook | Topic | Level | Duration |
|----------|-------|-------|----------|
| [01_Introduction_and_Fundamentals.ipynb](./01_Introduction_and_Fundamentals.ipynb) | sessions, clients, resources, credentials chain, Stubber preview | 🔰 Beginner | 45 min |
| [02_S3_Objects.ipynb](./02_S3_Objects.ipynb) | buckets, keys, put_object, get_object, list, delete, upload_file | 🔰 Beginner | 45 min |
| [03_S3_Presigned_URLs.ipynb](./03_S3_Presigned_URLs.ipynb) | generate_presigned_url, presigned POST, SigV4, expiry | 🔰→🎓 | 45 min |
| [04_Pagination_and_Waiters.ipynb](./04_Pagination_and_Waiters.ipynb) | paginators, JMESPath search, waiters, WaiterConfig | 🔰→🎓 | 45 min |
| [05_Error_Handling_and_Retries.ipynb](./05_Error_Handling_and_Retries.ipynb) | ClientError, error codes, client.exceptions, retry modes, timeouts | 🔰→🎓 | 50 min |
| [06_DynamoDB_Basics.ipynb](./06_DynamoDB_Basics.ipynb) | put_item, get_item, query, conditions, TypeSerializer, Decimal | 🔰→🎓 | 60 min |
| [07_SQS_and_SNS_Messaging.ipynb](./07_SQS_and_SNS_Messaging.ipynb) | send, receive, delete, batches, SNS publish, fan-out | 🎓 Intermediate | 50 min |
| [08_Testing_with_Stubber.ipynb](./08_Testing_with_Stubber.ipynb) | Stubber, ANY, add_client_error, dependency injection, test patterns | 🎓 Intermediate | 60 min |
| [09_Lambda_and_Mangum_Project.ipynb](./09_Lambda_and_Mangum_Project.ipynb) | Lambda handlers, Mangum, FastAPI, API Gateway events, end-to-end | 🎓 Intermediate | 75 min |
| [10_Production_and_Best_Practices.ipynb](./10_Production_and_Best_Practices.ipynb) | IAM least privilege, botocore Config, timeouts, client reuse, logging | 🎓 Intermediate | 50 min |

**Total Course Time:** ~9 hours of hands-on learning

---

## 🚀 Quick Start

### Prerequisites

- Python 3.12+
- **No AWS account needed** — every AWS call is answered by `botocore.stub.Stubber`, so nothing leaves your machine
- Each notebook sets dummy credentials (`AWS_ACCESS_KEY_ID=testing`) and region `us-east-1` in its Setup cell
- Basic Python knowledge

### 1. Install Dependencies

```bash
pip install -r ../requirements.txt
```

### 2. Start Jupyter

```bash
jupyter notebook
```

### 3. Begin with Notebook 01

Open `01_Introduction_and_Fundamentals.ipynb` and work through the notebooks in order.

---

## 📁 Project Structure

```
boto3/
├── 01_Introduction_and_Fundamentals.ipynb    # Start here!
├── 02_S3_Objects.ipynb
├── 03_S3_Presigned_URLs.ipynb
├── 04_Pagination_and_Waiters.ipynb
├── 05_Error_Handling_and_Retries.ipynb
├── 06_DynamoDB_Basics.ipynb
├── 07_SQS_and_SNS_Messaging.ipynb
├── 08_Testing_with_Stubber.ipynb
├── 09_Lambda_and_Mangum_Project.ipynb
├── 10_Production_and_Best_Practices.ipynb
├── README.md
└── Generated during course:
    └── outputs/    # small files uploaded/downloaded in Notebook 02
```

---

## 🎓 Learning Path

### For Beginners (New to boto3)

1. **Start with Notebook 01** - learn what a session, client and resource are before calling anything
2. **Work through 02-05** - S3, presigned URLs, pagination and error handling cover most day-to-day boto3 code
3. **Practice exercises** in each notebook before moving forward
4. **Skip advanced sections** (marked 🎓 INTERMEDIATE) on first pass
5. **Complete Notebook 09** - build and invoke a FastAPI app packaged as a Lambda function
6. **Return to advanced sections** later

### For Intermediate Students (Have boto3 experience)

1. **Skim Notebook 01** - review the credentials chain and why Stubber keeps you offline
2. **Focus on Notebooks 06-10** - DynamoDB, messaging, testing, Lambda and production config
3. **Complete all 🎓 INTERMEDIATE sections**
4. **Try practice exercises** at the end of each notebook

---

## 📚 Notebook Highlights

### Notebook 01: Introduction & Fundamentals
- What boto3 and botocore are, and how they relate
- Sessions, the default session and regions
- Clients (low-level, dicts) vs resources (objects)
- The credentials chain, and a first stubbed call

### Notebook 02: S3 Objects
- Buckets, keys and prefixes
- `put_object`, `get_object` and streaming bodies
- Listing and batch deleting
- Managed transfers with `upload_file` / `download_file`

### Notebook 03: S3 Presigned URLs
- Why presigned URLs exist
- Download and upload links with `generate_presigned_url`
- Browser form uploads with `generate_presigned_post`
- SigV4, expiry and what a URL leaks

### Notebook 04: Pagination & Waiters
- Why a single list call is not enough
- Paginators, `PaginationConfig` and JMESPath `search()`
- Waiters, `WaiterConfig` and `WaiterError`

### Notebook 05: Error Handling & Retries
- `ClientError` and its `response["Error"]["Code"]`
- Modeled exceptions on `client.exceptions`
- Retry modes (`legacy`, `standard`, `adaptive`) and timeouts with `botocore.config.Config`

### Notebook 06: DynamoDB Basics
- Tables, partition keys and sort keys
- Client vs `Table` resource, `TypeSerializer` / `TypeDeserializer`
- `Key` / `Attr` conditions, conditional writes and `Decimal`

### Notebook 07: SQS & SNS Messaging
- Queues vs topics
- Send, receive and delete; visibility timeout
- Batch sends with partial failures
- SNS publish, message attributes and fan-out to SQS

### Notebook 08: Testing with Stubber
- Stubber lifecycle: `activate`, `add_response`, `assert_no_pending_responses`
- `expected_params` and `ANY`
- Stubbing errors and resources
- Injecting clients so code is testable

### Notebook 09: Lambda & Mangum Project
- The Lambda handler contract: `event`, `context`, return value
- Wrapping a FastAPI app with Mangum
- Building a synthetic API Gateway HTTP API event
- A complete notes API backed by stubbed S3

### Notebook 10: Production & Best Practices
- IAM least-privilege policies
- `botocore.config.Config`: timeouts, retries, pool size, user agent
- Reusing clients across Lambda invocations
- Logging and a production checklist

---

## 🎯 What Makes This Course Special

✅ **Mixed-Level Approach**
- Clear markers for BEGINNER (🔰) and INTERMEDIATE (🎓) sections
- Detailed comments explain every line

✅ **Runs Anywhere**
- CPU only, no AWS account, no API keys, no network calls

✅ **Hands-On Learning**
- Practice exercises at end of each notebook
- Incremental complexity, ending in a complete project

---

## 🐛 Troubleshooting

### Common Issues & Solutions

#### 1. "Module not found" errors

```bash
pip install --upgrade -r ../requirements.txt
python -c "import boto3; print(boto3.__version__)"
```

#### 2. `UnStubbedResponseError: Unexpected API Call`

The code made one more AWS call than you stubbed. Every call needs its own `add_response` (or `add_client_error`), in order:

```python
stubber.add_response("head_object", {...})  # one per call, even for retries and waiters
```

#### 3. A waiter never succeeds against a stub

Waiters that match on HTTP status read `ResponseMetadata`, which Stubber does not add for you:

```python
stubber.add_response("head_object", {"ContentLength": 3, "ResponseMetadata": {"HTTPStatusCode": 200}})
```

#### 4. `RuntimeError: This event loop is already running` when calling a Mangum handler

Jupyter already runs an asyncio loop. Notebook 09 calls the handler from a worker thread with its own loop; real Lambda has no such loop, so the handler is called directly there.

#### 5. `NoCredentialsError` or `NoRegionError`

Run the notebook's Setup cell first. It sets dummy `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY` and `AWS_DEFAULT_REGION`.

---

## 📚 Additional Resources

- [boto3 documentation](https://boto3.amazonaws.com/v1/documentation/api/latest/index.html)
- [botocore Stubber reference](https://botocore.amazonaws.com/v1/documentation/api/latest/reference/stubber.html)
- [Mangum documentation](https://mangum.fastapiexpert.com/)
- [AWS Lambda Python handler guide](https://docs.aws.amazon.com/lambda/latest/dg/python-handler.html)
