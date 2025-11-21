# Project 7: Mail Notifier (Alerting)

## Overview
An AWS Lambda function that sends email notifications using Amazon SES (Simple Email Service), perfect for alerts from other automation like the Job Scraper.

## What You'll Learn
- **Amazon SES**: Sending emails programmatically
- **Email Formatting**: Creating both plain text and HTML emails
- **The Sandbox**: Understanding AWS email restrictions
- **Service Integration**: Connecting Lambda functions together

## The Hard Part
**Challenge**: The "Sandbox" - AWS SES starts in sandbox mode where you can only send to verified email addresses.

**Why?** To prevent spam abuse. New accounts are restricted.

**Solution**:
1. Verify both sender and recipient emails in SES Console
2. For production: Request "production access" to send to any email

## Prerequisites

1. **AWS Account** with configured credentials
2. **AWS CLI** installed
3. **Verified email addresses** in Amazon SES

## Setup

### Step 1: Verify Email Addresses

#### Option A: AWS Console
1. Go to **Amazon SES** → **Verified identities**
2. Click **Create identity**
3. Select **Email address**
4. Enter your email
5. Click **Create identity**
6. Check your inbox for verification email
7. Click verification link
8. Repeat for recipient email if different

#### Option B: AWS CLI
```bash
# Verify sender email
aws ses verify-email-identity --email-address your-email@example.com

# Verify recipient email
aws ses verify-email-identity --email-address recipient@example.com

# Check verification status
aws ses get-identity-verification-attributes \
    --identities your-email@example.com
```

### Step 2: Deploy Function
```bash
cd phase2-hybrid-cloud/07-mail-notifier
chmod +x deploy.sh
./deploy.sh
```

The script will prompt for:
- Sender email (must be verified)
- Recipient email (must be verified in sandbox)

## Usage

### Send Simple Email
```bash
aws lambda invoke \
    --function-name MailNotifierFunction \
    --payload '{"subject":"Hello","body":"This is a test"}' \
    response.json

cat response.json
```

### Send Job Alert
```bash
aws lambda invoke \
    --function-name MailNotifierFunction \
    --payload '{
        "jobs_found": 10,
        "jobs_matching": 3,
        "jobs": [
            {
                "title": "Junior Python Developer",
                "company": "Tech Corp",
                "link": "https://example.com/job1"
            }
        ]
    }' \
    response.json
```

### Integrate with Job Scraper

Update Job Scraper's `lambda_function.py`:
```python
import boto3

lambda_client = boto3.client('lambda')

# After finding jobs
if filtered_jobs:
    # Invoke mail notifier
    lambda_client.invoke(
        FunctionName='MailNotifierFunction',
        InvocationType='Event',  # Async
        Payload=json.dumps({
            'jobs_found': len(jobs),
            'jobs_matching': len(filtered_jobs),
            'jobs': filtered_jobs
        })
    )
```

## How It Works

### Email Structure
```python
ses_client.send_email(
    Source='sender@example.com',     # Verified email
    Destination={
        'ToAddresses': ['recipient@example.com']  # Verified in sandbox
    },
    Message={
        'Subject': {'Data': 'Subject line'},
        'Body': {
            'Text': {'Data': 'Plain text version'},
            'Html': {'Data': '<html>HTML version</html>'}
        }
    }
)
```

### HTML Email Template
```html
<html>
<head>
    <style>
        .header { background: #4CAF50; padding: 20px; }
        .job { margin: 10px 0; padding: 15px; }
    </style>
</head>
<body>
    <div class="header">
        <h1>Job Alert</h1>
    </div>
    <div class="job">
        <strong>Junior Developer</strong>
        <p>Company: Tech Corp</p>
        <a href="link">Apply Now</a>
    </div>
</body>
</html>
```

### Event Sources
The function can be triggered by:
- **Direct Invocation**: Manual testing
- **Other Lambdas**: Job scraper, monitoring alerts
- **SNS**: Centralized notification service
- **EventBridge**: Scheduled reports
- **API Gateway**: User-initiated emails

## SES Sandbox Limitations

| Sandbox | Production |
|---------|-----------|
| 200 emails/day | 50,000+ emails/day |
| Verified recipients only | Any email address |
| Verified sender domains | Any domain |

### Request Production Access
1. Go to **SES Console** → **Account dashboard**
2. Click **Request production access**
3. Fill out form:
   - Use case: "Automated job alerts"
   - Daily sending quota requested: 1,000
   - Describe how you handle bounces
4. Submit (usually approved in 24 hours)

## Challenges to Try

1. **Attachment Support**: Send PDF reports as attachments
2. **Email Templates**: Use SES templates for consistent branding
3. **Bounce Handling**: Track and remove invalid email addresses
4. **Bulk Emails**: Send to multiple recipients
5. **Personalization**: Dynamic content per recipient

## Common Pitfalls

1. **MessageRejected**: Recipient not verified → Verify in SES Console
2. **MailFromDomainNotVerified**: Sender not verified → Verify sender email
3. **SendingPaused**: Account suspended → Contact AWS support
4. **Daily Limit Exceeded**: Hit 200 email/day limit → Request production access
5. **Timeout**: Large attachments take time → Increase Lambda timeout

## Email Best Practices

### Technical
```python
# Always include plain text version
message = {
    'Body': {
        'Text': {'Data': 'Plain text'},
        'Html': {'Data': '<html>HTML version</html>'}
    }
}

# Set proper reply-to address
ses_client.send_email(
    Source='noreply@example.com',
    ReplyToAddresses=['support@example.com'],
    # ...
)

# Use BCC for multiple recipients (privacy)
Destination={
    'BccAddresses': ['user1@example.com', 'user2@example.com']
}
```

### Design
1. **Mobile-Friendly**: Use responsive HTML
2. **Clear CTA**: Prominent call-to-action buttons
3. **Unsubscribe**: Always include unsubscribe link
4. **Test**: Send test emails to check formatting

### Deliverability
1. **SPF/DKIM**: Configure for better delivery rates
2. **Avoid Spam Words**: "Free", "Click now", excessive punctuation!!!
3. **Monitor Bounces**: Remove invalid addresses
4. **Engagement**: High engagement = better deliverability

## Advanced Features

### Email Templates
```bash
# Create template
aws ses create-template --cli-input-json file://template.json

# Use template
ses_client.send_templated_email(
    Source='sender@example.com',
    Destination={'ToAddresses': ['recipient@example.com']},
    Template='JobAlertTemplate',
    TemplateData='{"job_count": "5", "jobs": [...]}'
)
```

### Configuration Sets
Track opens, clicks, bounces:
```python
ses_client.send_email(
    # ... standard params
    ConfigurationSetName='JobAlertTracking'
)
```

### Attachments
```python
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.application import MIMEApplication

msg = MIMEMultipart()
msg['Subject'] = 'Report'
msg['From'] = 'sender@example.com'
msg['To'] = 'recipient@example.com'

# Add text
msg.attach(MIMEText('See attached report', 'plain'))

# Add attachment
with open('report.pdf', 'rb') as f:
    attachment = MIMEApplication(f.read())
    attachment.add_header('Content-Disposition', 'attachment', filename='report.pdf')
    msg.attach(attachment)

# Send
ses_client.send_raw_email(
    Source='sender@example.com',
    Destinations=['recipient@example.com'],
    RawMessage={'Data': msg.as_string()}
)
```

## Monitoring

### CloudWatch Metrics
- **Send**: Total emails sent
- **Delivery**: Successfully delivered
- **Bounce**: Invalid addresses
- **Complaint**: Marked as spam
- **Reject**: Blocked by SES

### View Metrics
```bash
aws cloudwatch get-metric-statistics \
    --namespace AWS/SES \
    --metric-name Send \
    --start-time 2025-11-20T00:00:00Z \
    --end-time 2025-11-21T00:00:00Z \
    --period 3600 \
    --statistics Sum
```

### Set Up Alarms
```bash
aws cloudwatch put-metric-alarm \
    --alarm-name HighBounceRate \
    --metric-name Bounce \
    --namespace AWS/SES \
    --statistic Sum \
    --period 300 \
    --threshold 10 \
    --comparison-operator GreaterThanThreshold
```

## Cost Estimation

### SES Pricing (as of 2025)
- **Outbound**: $0.10 per 1,000 emails
- **Attachments**: +$0.12 per GB
- **Free Tier**: 62,000 emails/month (from EC2/Lambda)

### Example: Daily Job Alerts
- 1 email/day = 30 emails/month
- **Cost**: Free (well under limits)

## Troubleshooting

### Test Locally
```python
python lambda_function.py
```

### Check SES Sending Statistics
```bash
aws ses get-send-statistics
```

### View Suppression List
```bash
aws sesv2 list-suppressed-destinations
```

### Check Identity Status
```bash
aws ses get-identity-verification-attributes \
    --identities your-email@example.com
```

## Integration Examples

### With Job Scraper
```python
# In job scraper lambda_function.py
if filtered_jobs:
    boto3.client('lambda').invoke(
        FunctionName='MailNotifierFunction',
        InvocationType='Event',
        Payload=json.dumps({'jobs': filtered_jobs})
    )
```

### With SNS
```bash
# Create SNS topic
aws sns create-topic --name JobAlerts

# Subscribe Lambda
aws sns subscribe \
    --topic-arn arn:aws:sns:region:account:JobAlerts \
    --protocol lambda \
    --notification-endpoint arn:aws:lambda:region:account:function:MailNotifierFunction
```

## Next Steps

- Build email preference center (manage subscriptions)
- Add A/B testing for email content
- Implement email analytics dashboard
- Create drip campaign sequences
- Add SMS notifications (Amazon SNS)
