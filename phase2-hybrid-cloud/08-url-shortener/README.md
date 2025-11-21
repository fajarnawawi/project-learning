# Project 8: URL Shortener (Public Web App)

## Overview
A fully functional URL shortener with a public HTTPS API powered by AWS Lambda Function URLs and DynamoDB.

## What You'll Learn
- **Lambda Function URLs**: Creating public HTTP endpoints without API Gateway
- **HTTP Status Codes**: Using 301 redirects correctly
- **REST API Design**: Building a simple but complete API
- **Public APIs**: Managing authentication (or lack thereof) for public services

## The Hard Part
**Challenge**: HTTP Status Codes - You need to return `301 Moved Permanently` to tell browsers to redirect.

**Why 301?** It tells the browser "this resource has permanently moved to a new location." The browser automatically follows the redirect.

**Other common codes:**
- `200` = Success
- `201` = Created
- `400` = Bad Request
- `404` = Not Found
- `500` = Server Error

## Prerequisites

1. **AWS Account** with configured credentials
2. **AWS CLI** installed
3. **curl** (for testing)
4. **jq** (optional, for pretty JSON output)

## Deployment

```bash
cd phase2-hybrid-cloud/08-url-shortener
chmod +x deploy.sh
./deploy.sh
```

The script will:
1. Create DynamoDB table `ShortLinks`
2. Create Lambda function
3. Enable public Function URL
4. Test the deployment

**Output:** Your public URL shortener endpoint!

## Usage

### Create Short URL
```bash
# Basic usage
curl -X POST https://your-url.lambda-url.region.on.aws/ \
  -H "Content-Type: application/json" \
  -d '{"url": "https://github.com/anthropics/claude-code"}'

# Response:
{
  "short_url": "https://your-url.lambda-url.region.on.aws/abc123",
  "short_id": "abc123",
  "long_url": "https://github.com/anthropics/claude-code"
}
```

### Custom Short ID
```bash
curl -X POST https://your-url.lambda-url.region.on.aws/ \
  -H "Content-Type: application/json" \
  -d '{"url": "https://example.com", "custom_id": "github"}'

# Response:
{
  "short_url": "https://your-url.lambda-url.region.on.aws/github",
  "short_id": "github",
  "long_url": "https://example.com"
}
```

### Use Short URL
```bash
# In browser or with curl
curl -L https://your-url.lambda-url.region.on.aws/abc123
# Redirects to long URL
```

### Get Statistics
```bash
curl https://your-url.lambda-url.region.on.aws/stats/abc123

# Response:
{
  "short_id": "abc123",
  "long_url": "https://github.com/anthropics/claude-code",
  "clicks": 42,
  "created_at": 1700000000000
}
```

## How It Works

### Architecture
```
User Request → Lambda Function URL → Lambda Function → DynamoDB
                    ↓
              301 Redirect
                    ↓
            Destination URL
```

### API Routes

| Method | Path | Description |
|--------|------|-------------|
| GET | / | Home page with instructions |
| POST | / | Create short URL |
| GET | /{id} | Redirect to long URL |
| GET | /stats/{id} | Get link statistics |

### Request Routing
```python
def lambda_handler(event, context):
    method = event['requestContext']['http']['method']
    path = event['rawPath']

    if method == 'POST':
        return create_short_url(event)
    elif method == 'GET':
        if path.startswith('/stats/'):
            return get_statistics(path)
        else:
            return redirect_to_long_url(path)
```

### HTTP Redirect (The Key Part!)
```python
return {
    'statusCode': 301,  # Permanent redirect
    'headers': {
        'Location': long_url  # Where to redirect
    },
    'body': 'Redirecting...'
}
```

### Short ID Generation
```python
import hashlib
import random

def generate_short_id(url: str) -> str:
    # Hash URL for consistency
    url_hash = hashlib.md5(url.encode()).hexdigest()

    # Take first 6 chars + 2 random chars
    short_id = url_hash[:6] + random_chars(2)

    return short_id
```

### Click Tracking
```python
table.update_item(
    Key={'ShortID': short_id},
    UpdateExpression='SET Clicks = Clicks + :inc',
    ExpressionAttributeValues={':inc': 1}
)
```

## Lambda Function URLs

### What Are They?
Lambda Function URLs provide a dedicated HTTPS endpoint for your Lambda function without needing API Gateway.

### Key Features
- **Public or Private**: Choose authentication method
- **HTTPS Only**: Automatic SSL/TLS
- **No Cost**: Unlike API Gateway
- **Simpler**: No API Gateway configuration needed

### When to Use
- ✅ Simple APIs
- ✅ Webhooks
- ✅ Public services
- ✅ Prototypes

### When NOT to Use
- ❌ Need API keys
- ❌ Need rate limiting
- ❌ Need caching
- ❌ Complex routing

### Function URL vs API Gateway

| Feature | Function URL | API Gateway |
|---------|--------------|-------------|
| Cost | Free | $3.50 per million |
| Setup | 1 command | Multiple resources |
| Auth | Basic (AWS IAM or none) | Advanced (API keys, custom) |
| Rate Limiting | No | Yes |
| Caching | No | Yes |
| Custom Domains | Manual (Route 53) | Built-in |

## Challenges to Try

1. **Analytics Dashboard**: Track clicks over time, popular links
2. **Expiration**: Add TTL to auto-delete old links
3. **QR Codes**: Generate QR codes for short URLs
4. **Custom Domains**: Use your own domain (e.g., short.ly)
5. **Link Preview**: Return Open Graph metadata for rich previews

## Common Pitfalls

1. **403 Forbidden**: Function URL not public → Check auth type is NONE
2. **Redirect Not Working**: Wrong status code → Use 301, not 200
3. **Duplicate IDs**: Hash collision → Add randomness to ID generation
4. **Invalid URLs**: No validation → Validate URL format before saving
5. **CORS Issues**: Browser blocking → Add CORS headers

## Security Considerations

### This Is Public!
Since we set `auth-type NONE`, anyone can:
- Create short URLs
- Use short URLs
- View statistics

### Adding Protection

#### 1. API Keys
```python
def lambda_handler(event, context):
    api_key = event['headers'].get('x-api-key')

    if method == 'POST':  # Protect creation
        if api_key != os.environ['API_KEY']:
            return {'statusCode': 401, 'body': 'Unauthorized'}
```

#### 2. Rate Limiting
```python
import time

# Simple in-memory rate limit (better: use DynamoDB)
recent_requests = {}

def check_rate_limit(ip_address: str) -> bool:
    now = time.time()
    if ip_address in recent_requests:
        if now - recent_requests[ip_address] < 1:  # 1 req/sec
            return False
    recent_requests[ip_address] = now
    return True
```

#### 3. URL Validation
```python
BLACKLIST = ['malicious-site.com', 'spam.com']

def is_allowed_url(url: str) -> bool:
    domain = urlparse(url).netloc
    return domain not in BLACKLIST
```

## Advanced Features

### Custom Domains

#### Step 1: Create Certificate (ACM)
```bash
aws acm request-certificate \
    --domain-name short.yourdomain.com \
    --validation-method DNS
```

#### Step 2: Create CloudFront Distribution
```bash
# Point to Lambda Function URL as origin
```

#### Step 3: Update Route 53
```bash
# Add CNAME: short.yourdomain.com → CloudFront distribution
```

### Link Expiration
```python
import time

# When creating
expiry_time = int(time.time()) + 86400  # 24 hours

table.put_item(
    Item={
        'ShortID': short_id,
        'LongURL': long_url,
        'ExpiryTime': expiry_time,
        'TTL': expiry_time  # DynamoDB auto-deletes
    }
)

# When redirecting
if item.get('ExpiryTime', float('inf')) < time.time():
    return {'statusCode': 410, 'body': 'Link expired'}
```

### QR Code Generation
```python
import qrcode
import base64
from io import BytesIO

def generate_qr_code(url: str) -> str:
    qr = qrcode.QRCode(version=1, box_size=10, border=5)
    qr.add_data(url)
    qr.make(fit=True)

    img = qr.make_image(fill_color="black", back_color="white")

    buffer = BytesIO()
    img.save(buffer, format='PNG')
    img_base64 = base64.b64encode(buffer.getvalue()).decode()

    return f"data:image/png;base64,{img_base64}"

# Return HTML with QR code
html = f'<img src="{qr_data}" alt="QR Code"/>'
```

## Monitoring

### CloudWatch Metrics
- Invocations
- Errors
- Duration
- Concurrent Executions

### Custom Metrics
```python
cloudwatch = boto3.client('cloudwatch')

cloudwatch.put_metric_data(
    Namespace='URLShortener',
    MetricData=[{
        'MetricName': 'URLsCreated',
        'Value': 1,
        'Unit': 'Count'
    }]
)
```

### View Logs
```bash
aws logs tail /aws/lambda/URLShortenerFunction --follow
```

## Cost Estimation

### Lambda
- **Free Tier**: 1M requests/month
- **Paid**: $0.20 per 1M requests
- **Example**: 10,000 URLs created/month = Free

### DynamoDB
- **Free Tier**: 25 GB storage, 25 WCU/RCU
- **Paid**: $1.25 per 1M writes, $0.25 per 1M reads
- **Example**: 10,000 writes + 100,000 reads/month = Free

**Total Monthly Cost: $0** (under free tier)

## Troubleshooting

### Test Locally
```python
python lambda_function.py
```

### Check Function URL
```bash
aws lambda get-function-url-config --function-name URLShortenerFunction
```

### View DynamoDB Items
```bash
aws dynamodb scan --table-name ShortLinks --max-items 10
```

### Delete Function URL
```bash
aws lambda delete-function-url-config --function-name URLShortenerFunction
```

## Production Best Practices

1. **Error Handling**: Catch all exceptions
2. **Logging**: Log all operations
3. **Monitoring**: Set up CloudWatch alarms
4. **Backup**: Enable DynamoDB point-in-time recovery
5. **Testing**: Write unit tests for all functions
6. **Documentation**: Maintain API docs (Swagger/OpenAPI)

## Next Steps

- Add user authentication (AWS Cognito)
- Build web UI (React + Amplify)
- Implement link grouping/folders
- Add browser extensions
- Create mobile app
- Integrate with marketing tools (analytics, retargeting)
