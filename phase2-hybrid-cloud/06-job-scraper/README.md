# Project 6: Job Scraper (Serverless Automation)

## Overview
A serverless AWS Lambda function that automatically scrapes job listings daily and stores matches in DynamoDB.

## What You'll Learn
- **AWS Lambda**: Running code without managing servers
- **Web Scraping**: Extracting data from websites using BeautifulSoup
- **Cron Jobs (Cloud)**: Scheduling tasks with Amazon EventBridge
- **Deployment Packages**: Bundling dependencies for Lambda

## The Hard Part
**Challenge**: Dependencies - Lambda doesn't have libraries like `requests` or `beautifulsoup4` installed by default.

**Solution**: Create a "Deployment Package" - a zip file containing your code AND all dependencies. We install libraries into a folder, add our code, then zip everything.

## Prerequisites

1. **AWS Account** with configured credentials
2. **AWS CLI** installed and configured
3. **DynamoDB table** named `JobListings` with partition key `JobID` (String)

### Create DynamoDB Table
```bash
aws dynamodb create-table \
    --table-name JobListings \
    --attribute-definitions AttributeName=JobID,AttributeType=S \
    --key-schema AttributeName=JobID,KeyType=HASH \
    --billing-mode PAY_PER_REQUEST \
    --region us-east-1
```

## Deployment

### Method 1: Automated Script (Recommended)
```bash
cd phase2-hybrid-cloud/06-job-scraper
chmod +x deploy.sh
./deploy.sh
```

The script:
1. Creates deployment package with dependencies
2. Creates IAM role with necessary permissions
3. Creates/updates Lambda function
4. Tests the function

### Method 2: Manual Deployment

#### Step 1: Create Deployment Package
```bash
# Create package directory
mkdir package
cd package

# Install dependencies
pip install -r ../requirements.txt -t .

# Copy Lambda function
cp ../lambda_function.py .

# Create zip file
zip -r ../lambda_deployment.zip .
cd ..
```

#### Step 2: Create IAM Role
```bash
# Create trust policy file
cat > trust-policy.json << EOF
{
  "Version": "2012-10-17",
  "Statement": [{
    "Effect": "Allow",
    "Principal": {"Service": "lambda.amazonaws.com"},
    "Action": "sts:AssumeRole"
  }]
}
EOF

# Create role
aws iam create-role \
    --role-name JobScraperLambdaRole \
    --assume-role-policy-document file://trust-policy.json

# Attach policies
aws iam attach-role-policy \
    --role-name JobScraperLambdaRole \
    --policy-arn arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole

aws iam attach-role-policy \
    --role-name JobScraperLambdaRole \
    --policy-arn arn:aws:iam::aws:policy/AmazonDynamoDBFullAccess
```

#### Step 3: Create Lambda Function
```bash
# Get role ARN
ROLE_ARN=$(aws iam get-role --role-name JobScraperLambdaRole --query 'Role.Arn' --output text)

# Create function
aws lambda create-function \
    --function-name JobScraperFunction \
    --runtime python3.11 \
    --role $ROLE_ARN \
    --handler lambda_function.lambda_handler \
    --zip-file fileb://lambda_deployment.zip \
    --timeout 60 \
    --memory-size 512 \
    --environment Variables={DYNAMODB_TABLE=JobListings}
```

## Usage

### Manual Invocation
```bash
aws lambda invoke \
    --function-name JobScraperFunction \
    response.json

cat response.json
```

### View Logs
```bash
aws logs tail /aws/lambda/JobScraperFunction --follow
```

### Update Function Code
```bash
# After making changes
./deploy.sh
```

## Setting Up Scheduled Execution

### Using Amazon EventBridge (Recommended)

#### Option 1: AWS Console
1. Go to **Amazon EventBridge** → **Schedules**
2. Click **Create schedule**
3. Name: `JobScraperDaily`
4. Schedule pattern: `cron(0 9 * * ? *)`  (9 AM UTC daily)
5. Target: AWS Lambda → `JobScraperFunction`
6. Create schedule

#### Option 2: AWS CLI
```bash
# Create schedule
aws scheduler create-schedule \
    --name JobScraperDaily \
    --schedule-expression "cron(0 9 * * ? *)" \
    --flexible-time-window Mode=OFF \
    --target '{
        "Arn": "arn:aws:lambda:us-east-1:ACCOUNT_ID:function:JobScraperFunction",
        "RoleArn": "arn:aws:iam::ACCOUNT_ID:role/JobScraperLambdaRole"
    }'
```

### Cron Expression Examples
```
cron(0 9 * * ? *)     # Every day at 9 AM UTC
cron(0 */6 * * ? *)   # Every 6 hours
cron(0 9 ? * MON *)   # Every Monday at 9 AM
cron(0 0 1 * ? *)     # First day of every month
```

## How It Works

### Lambda Function Flow
```
1. EventBridge trigger → Lambda starts
2. Scrape job listings from website
3. Filter by keywords (junior, python, etc.)
4. Save matching jobs to DynamoDB
5. Return summary (X jobs found, Y saved)
```

### Web Scraping Process
```python
# 1. Send HTTP request
response = requests.get(url, headers={'User-Agent': '...'})

# 2. Parse HTML
soup = BeautifulSoup(response.text, 'html.parser')

# 3. Find elements
jobs = soup.find_all('div', class_='job-listing')

# 4. Extract data
for job in jobs:
    title = job.find('h2').text
    company = job.find('span', class_='company').text
```

### DynamoDB Storage
```python
table.put_item(
    Item={
        'JobID': 'company_title',
        'Title': 'Junior Python Developer',
        'Company': 'Tech Corp',
        'Link': 'https://...',
        'ScrapedAt': '2025-11-21T09:00:00'
    }
)
```

## Customization

### Change Target Website
Edit `lambda_function.py`:
```python
JOB_SEARCH_URL = "https://your-job-site.com/python-jobs"

# Update scraping logic for site structure
job_listings = soup.find_all('div', class_='job-card')  # Adjust selector
```

### Change Keywords
```python
KEYWORDS = ["senior", "python", "remote", "full-time"]
```

### Add More Data Points
```python
jobs.append({
    'title': title,
    'company': company,
    'location': job.find('span', class_='location').text,
    'salary': job.find('span', class_='salary').text,
    'description': job.find('div', class_='description').text,
    # ... more fields
})
```

## Challenges to Try

1. **Email Notifications**: Send email when jobs found (see Project 7)
2. **Multiple Sites**: Scrape from 3-5 different job boards
3. **Duplicate Detection**: Don't save the same job twice
4. **Advanced Filtering**: Filter by salary range, location, experience
5. **Trend Analysis**: Track which companies post most frequently

## Common Pitfalls

1. **403 Forbidden**: Website blocking requests → Add proper User-Agent header
2. **Timeout**: Scraping takes too long → Increase Lambda timeout (max 15 min)
3. **Module Not Found**: Forgot to include dependencies in zip file
4. **Empty Results**: Website changed structure → Update CSS selectors
5. **Rate Limiting**: Too many requests → Add delays between requests

## Web Scraping Best Practices

### Legal & Ethical
1. **Read robots.txt**: Check `https://site.com/robots.txt`
2. **Terms of Service**: Ensure scraping is allowed
3. **Rate Limiting**: Don't overwhelm servers (add delays)
4. **Use APIs**: Prefer official APIs when available

### Technical
```python
# Add delays between requests
import time
time.sleep(2)  # Wait 2 seconds

# Handle errors gracefully
try:
    response = requests.get(url, timeout=10)
    response.raise_for_status()
except requests.RequestException as e:
    print(f"Error: {e}")
    return []

# Use sessions for efficiency
session = requests.Session()
session.headers.update({'User-Agent': '...'})
```

## Monitoring

### CloudWatch Metrics
- Invocations: How many times function ran
- Duration: How long each execution took
- Errors: Failed invocations
- Throttles: Rate-limited requests

### View Metrics
```bash
aws cloudwatch get-metric-statistics \
    --namespace AWS/Lambda \
    --metric-name Invocations \
    --dimensions Name=FunctionName,Value=JobScraperFunction \
    --start-time 2025-11-20T00:00:00Z \
    --end-time 2025-11-21T00:00:00Z \
    --period 3600 \
    --statistics Sum
```

## Cost Estimation

### Lambda Pricing (as of 2025)
- **Free Tier**: 1M requests/month + 400,000 GB-seconds compute
- **Paid**: $0.20 per 1M requests + $0.0000166667 per GB-second

### Example: Daily Scraper
- 1 invocation/day = 30 invocations/month
- Duration: ~10 seconds at 512 MB
- **Cost**: Free (well under limits)

### DynamoDB
- 25 GB free storage
- 25 WCU/RCU free
- **Cost**: Free for this use case

## Troubleshooting

### Test Locally First
```bash
python lambda_function.py
```

### Check Permissions
```bash
aws iam get-role-policy --role-name JobScraperLambdaRole
```

### View Recent Logs
```bash
aws logs filter-log-events \
    --log-group-name /aws/lambda/JobScraperFunction \
    --start-time $(date -d '1 hour ago' +%s)000
```

## Next Steps

- Add email notifications (Project 7)
- Create dashboard to view scraped jobs
- Add API endpoint to query jobs
- Implement ML to rank job relevance
- Build Slack bot to post new jobs
