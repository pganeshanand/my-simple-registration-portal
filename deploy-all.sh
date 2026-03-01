#!/bin/bash

REGION="ap-southeast-2"
STACK_NAME="MySimpleRegistrationPortal"

echo "Running unit tests..."
source .venv/bin/activate
pytest tests/unit/ -v

if [ $? -ne 0 ]; then
    echo "Unit tests failed! Aborting deployment."
    exit 1
fi

echo "All tests passed. Deploying CDK stack..."
cdk deploy --require-approval never

if [ $? -ne 0 ]; then
    echo "CDK deployment failed!"
    exit 1
fi

echo "CDK deployment successful. Updating frontend configuration..."

# Get API URL from stack outputs
API_URL=$(aws cloudformation describe-stacks --stack-name $STACK_NAME --region $REGION --query "Stacks[0].Outputs[?OutputKey=='ApiURL'].OutputValue" --output text)

if [ -z "$API_URL" ]; then
    echo "Error: Could not find API URL."
    exit 1
fi

echo "Updating frontend/.env with API URL: $API_URL"
echo "REACT_APP_API_URL=$API_URL" > frontend/.env

echo "Building and deploying frontend..."

cd frontend
npm i
npm run build

cd ..
BUCKET_NAME=$(aws cloudformation describe-stacks --stack-name $STACK_NAME --region $REGION --query "Stacks[0].Outputs[?OutputKey=='BucketName'].OutputValue" --output text)

if [ -z "$BUCKET_NAME" ]; then
    echo "Error: Could not find bucket name."
    exit 1
fi

echo "Deploying to S3 bucket: $BUCKET_NAME"
aws s3 sync frontend/build/ s3://$BUCKET_NAME/ --delete --region $REGION

echo "Deployment complete!"
aws cloudformation describe-stacks --stack-name $STACK_NAME --region $REGION --query "Stacks[0].Outputs[?OutputKey=='FrontendURL'].OutputValue" --output text
