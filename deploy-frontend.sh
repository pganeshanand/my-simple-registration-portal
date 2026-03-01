#!/bin/bash

REGION="ap-southeast-2"
STACK_NAME="MySimpleRegistrationPortal"

echo "Building and deploying React frontend..."

# Build React app
cd frontend
npm run build

# Get bucket name from CDK output
cd ..
BUCKET_NAME=$(aws cloudformation describe-stacks --stack-name $STACK_NAME --region $REGION --query "Stacks[0].Outputs[?OutputKey=='BucketName'].OutputValue" --output text)

if [ -z "$BUCKET_NAME" ]; then
    echo "Error: Could not find bucket name. Make sure CDK stack is deployed."
    exit 1
fi

echo "Deploying to S3 bucket: $BUCKET_NAME"
aws s3 sync frontend/build/ s3://$BUCKET_NAME/ --delete --region $REGION

echo "Deployment complete!"
echo "Access your application at the FrontendURL from CDK outputs"
