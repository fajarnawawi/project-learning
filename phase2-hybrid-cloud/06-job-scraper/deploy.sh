#!/bin/bash

# Job Scraper - Deployment Script for AWS Lambda
# This script packages the function and dependencies into a deployment package

set -e

echo "================================"
echo "Job Scraper Lambda Deployment"
echo "================================"

# Configuration
FUNCTION_NAME="JobScraperFunction"
HANDLER="lambda_function.lambda_handler"
RUNTIME="python3.11"
ROLE_NAME="JobScraperLambdaRole"
REGION="us-east-1"

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "\n${YELLOW}Step 1: Creating deployment package...${NC}"

# Create package directory
rm -rf package
mkdir -p package

# Install dependencies to package directory
pip install -r requirements.txt -t package/

# Copy Lambda function
cp lambda_function.py package/

# Create zip file
cd package
zip -r ../lambda_deployment.zip . -q
cd ..

echo -e "${GREEN}✓ Deployment package created: lambda_deployment.zip${NC}"

echo -e "\n${YELLOW}Step 2: Checking if IAM role exists...${NC}"

# Check if role exists
if aws iam get-role --role-name $ROLE_NAME 2>/dev/null; then
    echo -e "${GREEN}✓ Role $ROLE_NAME already exists${NC}"
else
    echo "Creating IAM role..."

    # Create trust policy
    cat > trust-policy.json << EOF
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Principal": {
        "Service": "lambda.amazonaws.com"
      },
      "Action": "sts:AssumeRole"
    }
  ]
}
EOF

    # Create role
    aws iam create-role \
        --role-name $ROLE_NAME \
        --assume-role-policy-document file://trust-policy.json

    # Attach basic Lambda execution policy
    aws iam attach-role-policy \
        --role-name $ROLE_NAME \
        --policy-arn arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole

    # Attach DynamoDB policy
    aws iam attach-role-policy \
        --role-name $ROLE_NAME \
        --policy-arn arn:aws:iam::aws:policy/AmazonDynamoDBFullAccess

    echo -e "${GREEN}✓ IAM role created${NC}"
    echo "Waiting 10 seconds for role to propagate..."
    sleep 10
fi

# Get role ARN
ROLE_ARN=$(aws iam get-role --role-name $ROLE_NAME --query 'Role.Arn' --output text)

echo -e "\n${YELLOW}Step 3: Creating/updating Lambda function...${NC}"

# Check if function exists
if aws lambda get-function --function-name $FUNCTION_NAME 2>/dev/null; then
    echo "Updating existing function..."
    aws lambda update-function-code \
        --function-name $FUNCTION_NAME \
        --zip-file fileb://lambda_deployment.zip

    echo -e "${GREEN}✓ Function updated${NC}"
else
    echo "Creating new function..."
    aws lambda create-function \
        --function-name $FUNCTION_NAME \
        --runtime $RUNTIME \
        --role $ROLE_ARN \
        --handler $HANDLER \
        --zip-file fileb://lambda_deployment.zip \
        --timeout 60 \
        --memory-size 512 \
        --environment Variables={DYNAMODB_TABLE=JobListings}

    echo -e "${GREEN}✓ Function created${NC}"
fi

echo -e "\n${YELLOW}Step 4: Testing function...${NC}"

# Invoke function
aws lambda invoke \
    --function-name $FUNCTION_NAME \
    --payload '{}' \
    --region $REGION \
    response.json

cat response.json
echo ""

echo -e "\n${GREEN}================================${NC}"
echo -e "${GREEN}Deployment Complete!${NC}"
echo -e "${GREEN}================================${NC}"
echo ""
echo "Next steps:"
echo "1. Create DynamoDB table 'JobListings' (if not exists)"
echo "2. Set up EventBridge schedule to run this function"
echo "3. View logs in CloudWatch"
echo ""
echo "Useful commands:"
echo "  aws lambda invoke --function-name $FUNCTION_NAME response.json"
echo "  aws logs tail /aws/lambda/$FUNCTION_NAME --follow"
echo ""

# Cleanup
rm -f trust-policy.json
