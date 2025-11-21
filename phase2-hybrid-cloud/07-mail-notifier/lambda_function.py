"""
Mail Notifier - AWS Lambda function to send email alerts via SES
Demonstrates: Email sending, AWS SES, integration with other services
"""

import json
import boto3
from botocore.exceptions import ClientError
import os
from datetime import datetime

# Configuration
SENDER_EMAIL = os.environ.get('SENDER_EMAIL', 'your-verified-email@example.com')
RECIPIENT_EMAIL = os.environ.get('RECIPIENT_EMAIL', 'your-email@example.com')
AWS_REGION = os.environ.get('AWS_REGION', 'us-east-1')

# Initialize SES client
ses_client = boto3.client('ses', region_name=AWS_REGION)


def lambda_handler(event, context):
    """
    Main Lambda handler function.

    Can be triggered by:
    - EventBridge (scheduled emails)
    - SNS (notifications)
    - Other Lambda functions (job scraper results)
    - API Gateway (user-triggered emails)
    """
    print(f"Mail Notifier triggered at {datetime.now().isoformat()}")

    try:
        # Extract message from event
        message_data = extract_message_from_event(event)

        # Send email
        response = send_email(
            subject=message_data['subject'],
            body_text=message_data['body_text'],
            body_html=message_data.get('body_html')
        )

        return {
            'statusCode': 200,
            'body': json.dumps({
                'message': 'Email sent successfully',
                'messageId': response['MessageId']
            })
        }

    except ClientError as e:
        error_code = e.response['Error']['Code']
        error_message = e.response['Error']['Message']

        print(f"SES Error [{error_code}]: {error_message}")

        # Handle specific errors
        if error_code == 'MessageRejected':
            return handle_rejection_error(error_message)
        elif error_code == 'MailFromDomainNotVerified':
            return handle_verification_error()
        else:
            return {
                'statusCode': 500,
                'body': json.dumps({
                    'message': 'Failed to send email',
                    'error': error_message
                })
            }

    except Exception as e:
        print(f"Unexpected error: {str(e)}")
        return {
            'statusCode': 500,
            'body': json.dumps({
                'message': 'Unexpected error',
                'error': str(e)
            })
        }


def extract_message_from_event(event: dict) -> dict:
    """
    Extract email content from various event sources.
    """
    # Default message
    message = {
        'subject': 'Notification from AWS Lambda',
        'body_text': 'This is a test notification.',
        'body_html': None
    }

    # From direct invocation with payload
    if 'subject' in event and 'body' in event:
        message['subject'] = event['subject']
        message['body_text'] = event['body']
        if 'body_html' in event:
            message['body_html'] = event['body_html']

    # From SNS notification
    elif 'Records' in event and event['Records'][0].get('EventSource') == 'aws:sns':
        sns_message = event['Records'][0]['Sns']['Message']
        message['subject'] = event['Records'][0]['Sns'].get('Subject', 'SNS Notification')
        message['body_text'] = sns_message

    # From Job Scraper (example integration)
    elif 'jobs_found' in event:
        message = format_job_alert(event)

    return message


def send_email(subject: str, body_text: str, body_html: str = None) -> dict:
    """
    Send email using AWS SES.

    Args:
        subject: Email subject
        body_text: Plain text body
        body_html: HTML body (optional)

    Returns:
        SES response with MessageId
    """
    # Build email message
    message = {
        'Subject': {
            'Data': subject,
            'Charset': 'UTF-8'
        },
        'Body': {
            'Text': {
                'Data': body_text,
                'Charset': 'UTF-8'
            }
        }
    }

    # Add HTML body if provided
    if body_html:
        message['Body']['Html'] = {
            'Data': body_html,
            'Charset': 'UTF-8'
        }

    # Send email
    response = ses_client.send_email(
        Source=SENDER_EMAIL,
        Destination={
            'ToAddresses': [RECIPIENT_EMAIL]
        },
        Message=message
    )

    print(f"Email sent! Message ID: {response['MessageId']}")
    return response


def format_job_alert(event: dict) -> dict:
    """
    Format job scraper results into an email.
    """
    jobs_found = event.get('jobs_found', 0)
    jobs_matching = event.get('jobs_matching', 0)
    jobs_list = event.get('jobs', [])

    subject = f"🔔 Job Alert: {jobs_matching} New Matching Jobs!"

    # Plain text version
    body_text = f"""
Job Scraper Alert
-----------------

Found {jobs_found} total jobs
{jobs_matching} matching your criteria

"""

    if jobs_list:
        body_text += "Matching Jobs:\n\n"
        for i, job in enumerate(jobs_list, 1):
            body_text += f"{i}. {job['title']} at {job['company']}\n"
            body_text += f"   Link: {job.get('link', 'N/A')}\n\n"
    else:
        body_text += "No jobs found matching your criteria.\n"

    body_text += f"\nScraped at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"

    # HTML version
    body_html = f"""
<html>
<head>
    <style>
        body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
        .header {{ background: #4CAF50; color: white; padding: 20px; text-align: center; }}
        .content {{ padding: 20px; }}
        .job {{ background: #f4f4f4; margin: 10px 0; padding: 15px; border-left: 4px solid #4CAF50; }}
        .job-title {{ font-weight: bold; font-size: 16px; color: #2196F3; }}
        .job-company {{ color: #666; }}
        .footer {{ margin-top: 20px; padding: 10px; background: #f4f4f4; text-align: center; font-size: 12px; }}
    </style>
</head>
<body>
    <div class="header">
        <h1>🔔 Job Alert</h1>
        <p>{jobs_matching} New Matching Jobs!</p>
    </div>

    <div class="content">
        <p><strong>Summary:</strong></p>
        <ul>
            <li>Total jobs found: {jobs_found}</li>
            <li>Matching your criteria: {jobs_matching}</li>
        </ul>

        <h2>Matching Jobs:</h2>
"""

    if jobs_list:
        for job in jobs_list:
            body_html += f"""
        <div class="job">
            <div class="job-title">{job['title']}</div>
            <div class="job-company">Company: {job['company']}</div>
            <div><a href="{job.get('link', '#')}">View Job Posting →</a></div>
        </div>
"""
    else:
        body_html += "<p>No jobs found matching your criteria.</p>"

    body_html += f"""
    </div>

    <div class="footer">
        Scraped at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}<br>
        Powered by AWS Lambda + SES
    </div>
</body>
</html>
"""

    return {
        'subject': subject,
        'body_text': body_text,
        'body_html': body_html
    }


def handle_rejection_error(error_message: str) -> dict:
    """Handle email rejection errors."""
    return {
        'statusCode': 400,
        'body': json.dumps({
            'message': 'Email rejected',
            'error': error_message,
            'help': 'Check if recipient email is verified (required in SES Sandbox)'
        })
    }


def handle_verification_error() -> dict:
    """Handle email verification errors."""
    return {
        'statusCode': 403,
        'body': json.dumps({
            'message': 'Email address not verified',
            'help': 'Verify sender email in AWS SES Console: https://console.aws.amazon.com/ses/'
        })
    }


# For local testing
if __name__ == "__main__":
    # Test with simple message
    test_event = {
        'subject': 'Test Email from Lambda',
        'body': 'This is a test email sent from AWS Lambda using SES.'
    }

    result = lambda_handler(test_event, None)
    print(json.dumps(result, indent=2))

    # Test with job alert format
    job_test_event = {
        'jobs_found': 10,
        'jobs_matching': 3,
        'jobs': [
            {
                'title': 'Junior Python Developer',
                'company': 'Tech Corp',
                'link': 'https://example.com/job/1'
            },
            {
                'title': 'Entry Level Software Engineer',
                'company': 'Startup Inc',
                'link': 'https://example.com/job/2'
            }
        ]
    }

    result = lambda_handler(job_test_event, None)
    print(json.dumps(result, indent=2))
