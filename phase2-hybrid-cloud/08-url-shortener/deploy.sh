#!/bin/bash

# URL Shortener - Deployment Script
set -e

echo "================================"
echo "URL Shortener Lambda Deployment"
echo "================================"

FUNCTION_NAME="URLShortenerFunction"
HANDLER="lambda_function.lambda_handler"
RUNTIME="python3.11"
ROLE_NAME="URLShortenerLambdaRole"
TABLE_NAME="ShortLinks"
REGION="us-east-1"

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo -e "\n${YELLOW}Step 1: Creating DynamoDB table...${NC}"
if aws dynamodb describe-table --table-name $TABLE_NAME 2>/dev/null; then
    echo -e "${GREEN}✓ Table exists${NC}"
else
    aws dynamodb create-table \
        --table-name $TABLE_NAME \
        --attribute-definitions AttributeName=ShortID,AttributeType=S \
        --key-schema AttributeName=ShortID,KeyType=HASH \
        --billing-mode PAY_PER_REQUEST \
        --region $REGION
    echo -e "${GREEN}✓ Table created${NC}"
    echo "Waiting for table to be active..."
    aws dynamodb wait table-exists --table-name $TABLE_NAME
fi

echo -e "\n${YELLOW}Step 2: Creating deployment package...${NC}"
rm -rf package
mkdir -p package
pip install -r requirements.txt -t package/ -q
cp lambda_function.py package/
cd package
zip -r ../lambda_deployment.zip . -q
cd ..
echo -e "${GREEN}✓ Package created${NC}"

echo -e "\n${YELLOW}Step 3: Setting up IAM role...${NC}"
if aws iam get-role --role-name $ROLE_NAME 2>/dev/null; then
    echo -e "${GREEN}✓ Role exists${NC}"
else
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

    aws iam create-role \
        --role-name $ROLE_NAME \
        --assume-role-policy-document file://trust-policy.json

    aws iam attach-role-policy \
        --role-name $ROLE_NAME \
        --policy-arn arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole

    aws iam attach-role-policy \
        --role-name $ROLE_NAME \
        --policy-arn arn:aws:iam::aws:policy/AmazonDynamoDBFullAccess

    echo -e "${GREEN}✓ Role created${NC}"
    sleep 10
fi

ROLE_ARN=$(aws iam get-role --role-name $ROLE_NAME --query 'Role.Arn' --output text)

echo -e "\n${YELLOW}Step 4: Creating/updating Lambda function...${NC}"
if aws lambda get-function --function-name $FUNCTION_NAME 2>/dev/null; then
    aws lambda update-function-code \
        --function-name $FUNCTION_NAME \
        --zip-file fileb://lambda_deployment.zip -q
    echo -e "${GREEN}✓ Function updated${NC}"
else
    aws lambda create-function \
        --function-name $FUNCTION_NAME \
        --runtime $RUNTIME \
        --role $ROLE_ARN \
        --handler $HANDLER \
        --zip-file fileb://lambda_deployment.zip \
        --timeout 10 \
        --memory-size 256 \
        --environment Variables={DYNAMODB_TABLE=$TABLE_NAME,AWS_REGION=$REGION}
    echo -e "${GREEN}✓ Function created${NC}"
fi

echo -e "\n${YELLOW}Step 5: Creating Function URL (Public Access)...${NC}"
FUNCTION_URL=$(aws lambda get-function-url-config --function-name $FUNCTION_NAME 2>/dev/null | jq -r '.FunctionUrl' || echo "")

if [ -z "$FUNCTION_URL" ]; then
    FUNCTION_URL=$(aws lambda create-function-url-config \
        --function-name $FUNCTION_NAME \
        --auth-type NONE \
        --query 'FunctionUrl' \
        --output text)

    aws lambda add-permission \
        --function-name $FUNCTION_NAME \
        --statement-id FunctionURLAllowPublicAccess \
        --action lambda:InvokeFunctionUrl \
        --principal "*" \
        --function-url-auth-type NONE

    echo -e "${GREEN}✓ Function URL created${NC}"
else
    echo -e "${GREEN}✓ Function URL exists${NC}"
fi

# Update BASE_URL environment variable
aws lambda update-function-configuration \
    --function-name $FUNCTION_NAME \
    --environment Variables={DYNAMODB_TABLE=$TABLE_NAME,AWS_REGION=$REGION,BASE_URL=$FUNCTION_URL} -q

echo -e "\n${YELLOW}Step 6: Testing...${NC}"
echo "Creating short URL..."
curl -X POST "$FUNCTION_URL" \
    -H "Content-Type: application/json" \
    -d '{"url":"https://github.com/anthropics/claude-code"}' \
    -s | jq .

echo ""
echo -e "${GREEN}================================${NC}"
echo -e "${GREEN}Deployment Complete!${NC}"
echo -e "${GREEN}================================${NC}"
echo ""
echo "Your URL Shortener is live at:"
echo -e "${YELLOW}$FUNCTION_URL${NC}"
echo ""
echo "Try it:"
echo "  # Create short URL"
echo "  curl -X POST $FUNCTION_URL -H 'Content-Type: application/json' -d '{\"url\":\"https://example.com\"}'"
echo ""
echo "  # Visit short URL in browser"
echo "  Open: \${FUNCTION_URL}abc123"
echo ""
echo "  # Get statistics"
echo "  curl \${FUNCTION_URL}stats/abc123"
echo ""

rm -f trust-policy.json
