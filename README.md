
# Welcome to your CDK Python project!

This is a registration portal project built with AWS CDK (Python) for infrastructure and React for the frontend.

## Prerequisites

- Python 3.x with venv package
- Node.js and npm
- AWS CLI configured with appropriate credentials
- AWS CDK CLI installed (`npm install -g aws-cdk`)

## Initial Setup

1. Create and activate virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate.bat
```

2. Install Python dependencies:

```bash
pip install -r requirements.txt
```

3. Install frontend dependencies:

```bash
cd frontend
npm install
cd ..
```

4. Update frontend API URL:

After deploying the backend, update the API URL in `frontend/.env`:

```bash
REACT_APP_API_URL=<Your API Gateway URL from stack outputs>
```

Example: `REACT_APP_API_URL=https://abc123.execute-api.ap-southeast-2.amazonaws.com/prod/`

## Deployment

### Option 1: Deploy Everything at Once (Recommended)

Run the automated deployment script:

```bash
./deploy-all.sh
```

This will:
1. Deploy the CDK infrastructure stack (API Gateway, Lambda, DynamoDB, Cognito, S3, CloudFront)
2. Automatically update `frontend/.env` with the API URL
3. Build the React frontend
4. Deploy the frontend to S3
5. Display the frontend URL

### Option 2: Deploy Separately

**Step 1: Deploy Backend Infrastructure:**

```bash
source .venv/bin/activate
cdk deploy
```

Note the `ApiURL` from the stack outputs.

**Step 2: Update Frontend Configuration:**

Update `frontend/.env` with the API URL from step 1:

```bash
REACT_APP_API_URL=https://your-api-id.execute-api.region.amazonaws.com/prod/
```

**Step 3: Deploy Frontend:**

```bash
bash deploy-frontend.sh
```

## Useful CDK Commands

 * `cdk ls`          list all stacks in the app
 * `cdk synth`       emits the synthesized CloudFormation template
 * `cdk deploy`      deploy this stack to your default AWS account/region
 * `cdk diff`        compare deployed stack with current state
 * `cdk docs`        open CDK documentation
 * `cdk destroy`     delete the stack from AWS

## Destroying the Stack

To completely remove all resources when no longer needed:

```bash
source .venv/bin/activate
cdk destroy
```

This will delete:
- CloudFront distribution
- S3 buckets (frontend and uploads)
- API Gateway
- Lambda functions
- DynamoDB table
- Cognito User Pool
- All associated IAM roles and policies

**Note:** The S3 buckets are configured with `auto_delete_objects=True`, so all files will be automatically deleted before the buckets are removed.

## Stack Outputs

After deployment, you'll get:
- **FrontendURL**: CloudFront URL to access the application
- **ApiURL**: API Gateway endpoint
- **BucketName**: S3 bucket name for frontend files
- **UserPoolId**: Cognito User Pool ID

## Architecture

- **Frontend**: React app hosted on S3, served via CloudFront with Origin Access Control (OAC)
- **Backend**: API Gateway + Lambda functions
- **Database**: DynamoDB for user data
- **Authentication**: AWS Cognito
- **Storage**: S3 for file uploads

## Troubleshooting

**If CloudFront shows Access Denied:**
- Wait 2-3 minutes for CloudFront distribution to fully deploy
- Run cache invalidation: `aws cloudfront create-invalidation --distribution-id <DIST_ID> --paths "/*"`

**If CDK commands fail:**
- Ensure virtual environment is activated: `source .venv/bin/activate`
- Reinstall dependencies: `pip install -r requirements.txt`

**If frontend build fails:**
- Install dependencies: `cd frontend && npm install`
- Check Node.js version compatibility

Enjoy!
