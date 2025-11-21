#!/bin/bash

# Mail Notifier - Deployment Script for AWS Lambda
set -e

echo "================================"
echo "Mail Notifier Lambda Deployment"
echo "================================"

# Configuration
FUNCTION_NAME="MailNotifierFunction"
HANDLER="lambda_function.lambda_handler"
RUNTIME="python3.11"
ROLE_NAME="MailNotifierLambdaRole"
REGION="us-east-1"

# Get user input for email addresses
echo ""
read -p "Enter sender email (must be verified in SES): " SENDER_EMAIL
read -p "Enter recipient email (must be verified in SES Sandbox): " RECIPIENT_EMAIL

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo -e "\n${YELLOW}Step 1: Creating deployment package...${NC}"
rm -rf package
mkdir -p package
pip install -r requirements.txt -t package/ -q
cp lambda_function.py package/
cd package
zip -r ../lambda_deployment.zip . -q
cd ..
echo -e "${GREEN}✓ Deployment package created${NC}"

echo -e "\n${YELLOW}Step 2: Setting up IAM role...${NC}"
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
        --policy-arn arn:aws:iam::aws:policy/AmazonSESFullAccess

    echo -e "${GREEN}✓ Role created${NC}"
    sleep 10
fi

ROLE_ARN=$(aws iam get-role --role-name $ROLE_NAME --query 'Role.Arn' --output text)

echo -e "\n${YELLOW}Step 3: Creating/updating Lambda function...${NC}"
if aws lambda get-function --function-name $FUNCTION_NAME 2>/dev/null; then
    aws lambda update-function-code \
        --function-name $FUNCTION_NAME \
        --zip-file fileb://lambda_deployment.zip -q

    aws lambda update-function-configuration \
        --function-name $FUNCTION_NAME \
        --environment Variables={SENDER_EMAIL=$SENDER_EMAIL,RECIPIENT_EMAIL=$RECIPIENT_EMAIL,AWS_REGION=$REGION} -q

    echo -e "${GREEN}✓ Function updated${NC}"
else
    aws lambda create-function \
        --function-name $FUNCTION_NAME \
        --runtime $RUNTIME \
        --role $ROLE_ARN \
        --handler $HANDLER \
        --zip-file fileb://lambda_deployment.zip \
        --timeout 30 \
        --memory-size 256 \
        --environment Variables={SENDER_EMAIL=$SENDER_EMAIL,RECIPIENT_EMAIL=$RECIPIENT_EMAIL,AWS_REGION=$REGION}

    echo -e "${GREEN}✓ Function created${NC}"
fi

echo -e "\n${YELLOW}Step 4: Testing function...${NC}"
aws lambda invoke \
    --function-name $FUNCTION_NAME \
    --payload '{"subject":"Test from Lambda","body":"This is a test email!"}' \
    response.json

cat response.json
echo ""

echo -e "\n${GREEN}================================${NC}"
echo -e "${GREEN}Deployment Complete!${NC}"
echo -e "${GREEN}================================${NC}"
echo ""
echo "IMPORTANT: Verify email addresses in SES Console"
echo "https://console.aws.amazon.com/ses/home?region=$REGION#verified-senders"
echo ""
echo "Next steps:"
echo "1. Verify sender and recipient emails in SES"
echo "2. Test function: aws lambda invoke --function-name $FUNCTION_NAME response.json"
echo "3. Request production access to send to any email"
echo ""

rm -f trust-policy.json
