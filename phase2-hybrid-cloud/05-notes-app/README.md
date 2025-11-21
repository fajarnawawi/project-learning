# Project 5: Notes App (Hybrid GUI)

## Overview
A desktop notes application with a Tkinter GUI that stores data in AWS DynamoDB, demonstrating hybrid local/cloud architecture.

## What You'll Learn
- **GUI Development**: Building interfaces with Tkinter
- **AWS SDK (boto3)**: Connecting Python code to AWS services
- **DynamoDB**: NoSQL database operations (put, get, scan, delete)
- **Authentication**: AWS credential management

## The Hard Part
**Challenge**: Authentication - You must configure AWS credentials before Python can talk to AWS.

**Solution**: Run `aws configure` in your terminal to set up credentials. This creates `~/.aws/credentials` that boto3 automatically reads.

## Prerequisites

### 1. AWS Account
Sign up at https://aws.amazon.com/free

### 2. Install AWS CLI
```bash
# macOS
brew install awscli

# Linux
sudo apt install awscli

# Windows
Download from: https://aws.amazon.com/cli
```

### 3. Configure AWS Credentials
```bash
aws configure
```

Enter:
- Access Key ID (from AWS Console → IAM → Users → Security Credentials)
- Secret Access Key
- Default region (e.g., `us-east-1`)
- Output format (press Enter for default)

### 4. Create DynamoDB Table

#### Option A: AWS Console
1. Go to AWS Console → DynamoDB
2. Click "Create table"
3. Table name: `Notes`
4. Partition key: `NoteID` (String)
5. Leave other settings as default
6. Click "Create table"

#### Option B: AWS CLI
```bash
aws dynamodb create-table \
    --table-name Notes \
    --attribute-definitions AttributeName=NoteID,AttributeType=S \
    --key-schema AttributeName=NoteID,KeyType=HASH \
    --billing-mode PAY_PER_REQUEST \
    --region us-east-1
```

## Setup

```bash
cd phase2-hybrid-cloud/05-notes-app
pip install -r requirements.txt
python notes_app.py
```

## Usage

### Creating a Note
1. Click "New Note"
2. Enter a title
3. Type your content
4. Click "Save"

### Loading Notes
- All notes appear in the left sidebar
- Click any note to view/edit it
- Click "Refresh" to reload from cloud

### Deleting a Note
1. Select a note
2. Click "Delete"
3. Confirm deletion

## How It Works

### AWS Connection
```python
# Initialize DynamoDB resource
dynamodb = boto3.resource('dynamodb', region_name='us-east-1')
table = dynamodb.Table('Notes')
```

### Saving a Note
```python
table.put_item(
    Item={
        'NoteID': str(uuid.uuid4()),  # Unique ID
        'Title': 'My Note',
        'Content': 'Note content here',
        'LastModified': datetime.now().isoformat()
    }
)
```

### Loading All Notes
```python
response = table.scan()  # Gets all items
notes = response['Items']
```

### Deleting a Note
```python
table.delete_item(
    Key={'NoteID': 'abc-123-def'}
)
```

## DynamoDB Concepts

### NoSQL vs SQL
| SQL (Relational) | NoSQL (DynamoDB) |
|------------------|------------------|
| Tables, rows, columns | Tables, items, attributes |
| Fixed schema | Flexible schema |
| JOIN operations | No joins (denormalize data) |
| ACID transactions | Eventually consistent |

### Key Terminology
- **Table**: Collection of items (like a database table)
- **Item**: Single record (like a row)
- **Attribute**: Field in an item (like a column)
- **Partition Key**: Unique identifier (must be unique)
- **Sort Key**: Optional secondary key for sorting

### Primary Key Types
```python
# Simple Primary Key (Partition Key only)
Key: {'NoteID': 'abc-123'}

# Composite Primary Key (Partition Key + Sort Key)
Key: {'UserID': 'user1', 'Timestamp': '2025-11-21'}
```

## Challenges to Try

1. **User Authentication**: Add login and separate notes per user
2. **Rich Text Editing**: Add bold, italic, bullet points
3. **Tags/Categories**: Group notes by tags
4. **Search Function**: Search notes by keyword
5. **Attachments**: Store images in S3 and link to notes

## Common Pitfalls

1. **NoCredentialsError**: Run `aws configure` first
2. **ResourceNotFoundException**: Create the DynamoDB table
3. **AccessDeniedException**: IAM user needs DynamoDB permissions
4. **Tkinter not found**: Install python3-tk (Linux) or ensure Python has Tk support
5. **Region Mismatch**: Ensure code and table are in the same AWS region

## Cost Considerations

### DynamoDB Pricing (as of 2025)
- **Free Tier**: 25 GB storage, 25 read/write capacity units
- **Pay Per Request**: $1.25 per million write requests, $0.25 per million read requests

For this notes app:
- ~100 notes = <1 MB
- Typical usage = <1000 requests/month
- **Cost**: Effectively free under AWS Free Tier

## Security Best Practices

1. **IAM Policies**: Create a user with only DynamoDB access
```json
{
  "Version": "2012-10-17",
  "Statement": [{
    "Effect": "Allow",
    "Action": [
      "dynamodb:PutItem",
      "dynamodb:GetItem",
      "dynamodb:Scan",
      "dynamodb:DeleteItem"
    ],
    "Resource": "arn:aws:dynamodb:us-east-1:*:table/Notes"
  }]
}
```

2. **Never Commit Credentials**: Add to `.gitignore`:
```
.aws/
credentials
*.pem
```

3. **Rotate Keys**: Periodically regenerate AWS access keys

## Troubleshooting

### "Unable to locate credentials"
```bash
# Verify credentials are configured
aws sts get-caller-identity

# Should return your AWS account info
```

### "Table does not exist"
```bash
# List all tables
aws dynamodb list-tables

# Verify region
aws configure get region
```

### GUI doesn't appear
```bash
# Linux: Install Tkinter
sudo apt install python3-tk

# macOS: Use Python from python.org (includes Tk)
# Windows: Tk included by default
```

## Next Steps

- Add web interface using Flask
- Implement real-time sync across devices
- Add offline mode with local caching
- Build mobile app using AWS Amplify
- Add collaboration features (share notes)
