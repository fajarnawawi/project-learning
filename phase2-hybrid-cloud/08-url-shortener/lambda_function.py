"""
URL Shortener - AWS Lambda function with public HTTPS endpoint
Demonstrates: Lambda Function URLs, DynamoDB, HTTP redirects, public APIs
"""

import json
import boto3
from boto3.dynamodb.conditions import Key
import os
import hashlib
import string
import random
from urllib.parse import urlparse

# Configuration
DYNAMODB_TABLE = os.environ.get('DYNAMODB_TABLE', 'ShortLinks')
BASE_URL = os.environ.get('BASE_URL', 'https://your-lambda-url.lambda-url.region.on.aws/')
AWS_REGION = os.environ.get('AWS_REGION', 'us-east-1')

# Initialize DynamoDB
dynamodb = boto3.resource('dynamodb', region_name=AWS_REGION)
table = dynamodb.Table(DYNAMODB_TABLE)


def lambda_handler(event, context):
    """
    Main Lambda handler for URL shortener.

    Routes:
    - POST /     -> Create short URL
    - GET /{id}  -> Redirect to long URL
    - GET /stats/{id} -> Get link statistics
    """
    print(f"Event: {json.dumps(event)}")

    # Extract HTTP method and path
    http_method = event.get('requestContext', {}).get('http', {}).get('method', 'GET')
    raw_path = event.get('rawPath', '/')

    try:
        # Route requests
        if http_method == 'POST':
            return create_short_url(event)
        elif http_method == 'GET':
            if raw_path.startswith('/stats/'):
                short_id = raw_path.replace('/stats/', '')
                return get_statistics(short_id)
            elif raw_path != '/':
                short_id = raw_path.lstrip('/')
                return redirect_to_long_url(short_id)
            else:
                return get_home_page()
        else:
            return {
                'statusCode': 405,
                'body': json.dumps({'error': 'Method not allowed'})
            }

    except Exception as e:
        print(f"Error: {str(e)}")
        return {
            'statusCode': 500,
            'body': json.dumps({'error': 'Internal server error', 'details': str(e)})
        }


def create_short_url(event: dict) -> dict:
    """
    Create a new short URL.

    Request body:
    {
        "url": "https://example.com/very/long/url",
        "custom_id": "optional-custom-id"  (optional)
    }
    """
    try:
        # Parse request body
        body = json.loads(event.get('body', '{}'))
        long_url = body.get('url')
        custom_id = body.get('custom_id')

        # Validate URL
        if not long_url:
            return {
                'statusCode': 400,
                'headers': {'Content-Type': 'application/json'},
                'body': json.dumps({'error': 'Missing "url" parameter'})
            }

        if not is_valid_url(long_url):
            return {
                'statusCode': 400,
                'headers': {'Content-Type': 'application/json'},
                'body': json.dumps({'error': 'Invalid URL format'})
            }

        # Generate or use custom short ID
        if custom_id:
            if not is_valid_custom_id(custom_id):
                return {
                    'statusCode': 400,
                    'headers': {'Content-Type': 'application/json'},
                    'body': json.dumps({'error': 'Invalid custom ID (use alphanumeric, 3-20 chars)'})
                }
            short_id = custom_id
        else:
            short_id = generate_short_id(long_url)

        # Check if short ID already exists
        response = table.get_item(Key={'ShortID': short_id})
        if 'Item' in response:
            return {
                'statusCode': 409,
                'headers': {'Content-Type': 'application/json'},
                'body': json.dumps({
                    'error': 'Short ID already exists',
                    'short_id': short_id
                })
            }

        # Save to DynamoDB
        table.put_item(
            Item={
                'ShortID': short_id,
                'LongURL': long_url,
                'Clicks': 0,
                'CreatedAt': context.get_remaining_time_in_millis() if context else 0
            }
        )

        # Return success
        short_url = f"{BASE_URL}{short_id}"
        return {
            'statusCode': 201,
            'headers': {'Content-Type': 'application/json'},
            'body': json.dumps({
                'short_url': short_url,
                'short_id': short_id,
                'long_url': long_url
            })
        }

    except json.JSONDecodeError:
        return {
            'statusCode': 400,
            'headers': {'Content-Type': 'application/json'},
            'body': json.dumps({'error': 'Invalid JSON in request body'})
        }


def redirect_to_long_url(short_id: str) -> dict:
    """
    Redirect to the long URL for a given short ID.

    Returns HTTP 301 (Permanent Redirect)
    """
    try:
        # Look up short ID in DynamoDB
        response = table.get_item(Key={'ShortID': short_id})

        if 'Item' not in response:
            return {
                'statusCode': 404,
                'headers': {'Content-Type': 'text/html'},
                'body': '<html><body><h1>404 - Short URL Not Found</h1></body></html>'
            }

        item = response['Item']
        long_url = item['LongURL']

        # Increment click counter
        table.update_item(
            Key={'ShortID': short_id},
            UpdateExpression='SET Clicks = Clicks + :inc',
            ExpressionAttributeValues={':inc': 1}
        )

        # Return redirect response
        return {
            'statusCode': 301,  # Permanent redirect
            'headers': {
                'Location': long_url,
                'Content-Type': 'text/html'
            },
            'body': f'<html><body>Redirecting to <a href="{long_url}">{long_url}</a>...</body></html>'
        }

    except Exception as e:
        print(f"Redirect error: {str(e)}")
        return {
            'statusCode': 500,
            'headers': {'Content-Type': 'text/html'},
            'body': '<html><body><h1>500 - Error</h1></body></html>'
        }


def get_statistics(short_id: str) -> dict:
    """
    Get statistics for a short URL.
    """
    try:
        response = table.get_item(Key={'ShortID': short_id})

        if 'Item' not in response:
            return {
                'statusCode': 404,
                'headers': {'Content-Type': 'application/json'},
                'body': json.dumps({'error': 'Short URL not found'})
            }

        item = response['Item']
        return {
            'statusCode': 200,
            'headers': {'Content-Type': 'application/json'},
            'body': json.dumps({
                'short_id': short_id,
                'long_url': item['LongURL'],
                'clicks': item.get('Clicks', 0),
                'created_at': item.get('CreatedAt', 0)
            })
        }

    except Exception as e:
        print(f"Stats error: {str(e)}")
        return {
            'statusCode': 500,
            'headers': {'Content-Type': 'application/json'},
            'body': json.dumps({'error': str(e)})
        }


def get_home_page() -> dict:
    """
    Return simple home page with usage instructions.
    """
    html = """
<html>
<head>
    <title>URL Shortener</title>
    <style>
        body { font-family: Arial; max-width: 800px; margin: 50px auto; padding: 20px; }
        code { background: #f4f4f4; padding: 2px 6px; border-radius: 3px; }
        pre { background: #f4f4f4; padding: 15px; border-radius: 5px; overflow-x: auto; }
    </style>
</head>
<body>
    <h1>🔗 URL Shortener API</h1>
    <p>Turn long URLs into short, shareable links!</p>

    <h2>Create Short URL</h2>
    <pre>
curl -X POST YOUR_FUNCTION_URL \\
  -H "Content-Type: application/json" \\
  -d '{"url": "https://example.com/very/long/url"}'
    </pre>

    <h2>Custom Short ID (Optional)</h2>
    <pre>
curl -X POST YOUR_FUNCTION_URL \\
  -H "Content-Type: application/json" \\
  -d '{"url": "https://example.com", "custom_id": "mylink"}'
    </pre>

    <h2>Use Short URL</h2>
    <p>Visit: <code>YOUR_FUNCTION_URL/abc123</code></p>

    <h2>Get Statistics</h2>
    <p>Visit: <code>YOUR_FUNCTION_URL/stats/abc123</code></p>
</body>
</html>
"""
    return {
        'statusCode': 200,
        'headers': {'Content-Type': 'text/html'},
        'body': html
    }


def generate_short_id(url: str, length: int = 6) -> str:
    """
    Generate a short ID using hash of URL + random chars.
    """
    # Hash the URL for consistency
    url_hash = hashlib.md5(url.encode()).hexdigest()

    # Take first characters of hash
    short_id = url_hash[:length]

    # Add random chars to ensure uniqueness
    chars = string.ascii_letters + string.digits
    short_id += ''.join(random.choices(chars, k=2))

    return short_id


def is_valid_url(url: str) -> bool:
    """
    Validate URL format.
    """
    try:
        result = urlparse(url)
        return all([result.scheme, result.netloc])
    except:
        return False


def is_valid_custom_id(custom_id: str) -> bool:
    """
    Validate custom short ID (alphanumeric, 3-20 chars).
    """
    if not custom_id or len(custom_id) < 3 or len(custom_id) > 20:
        return False
    return custom_id.isalnum()


# For local testing
if __name__ == "__main__":
    # Test create
    create_event = {
        'requestContext': {'http': {'method': 'POST'}},
        'rawPath': '/',
        'body': json.dumps({'url': 'https://example.com/test'})
    }

    result = lambda_handler(create_event, None)
    print("Create result:")
    print(json.dumps(result, indent=2))

    # Test redirect
    redirect_event = {
        'requestContext': {'http': {'method': 'GET'}},
        'rawPath': '/abc123'
    }

    result = lambda_handler(redirect_event, None)
    print("\nRedirect result:")
    print(json.dumps(result, indent=2))
