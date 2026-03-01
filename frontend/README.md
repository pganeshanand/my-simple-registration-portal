# React Frontend Deployment Instructions

## Setup and Build

1. **Install frontend dependencies:**
   ```bash
   cd frontend
   npm install
   ```

2. **Deploy CDK stack first to get API URL:**
   ```bash
   cd ..
   cdk deploy
   ```
   Note the `ApiURL` output value.

3. **Create environment file for React:**
   ```bash
   cd frontend
   echo "REACT_APP_API_URL=<YOUR_API_URL_FROM_CDK_OUTPUT>" > .env
   ```
   Replace `<YOUR_API_URL_FROM_CDK_OUTPUT>` with the actual API URL from step 2.

4. **Build React app:**
   ```bash
   npm run build
   ```

5. **Deploy frontend to S3:**
   ```bash
   cd ..
   aws s3 sync frontend/build/ s3://<FRONTEND_BUCKET_NAME>/ --delete
   ```
   Replace `<FRONTEND_BUCKET_NAME>` with the BucketName output from CDK.

6. **Invalidate CloudFront cache:**
   ```bash
   aws cloudfront create-invalidation --distribution-id <DISTRIBUTION_ID> --paths "/*"
   ```

## Access the Application

Open the `FrontendURL` from CDK output in your browser.

## Development Mode

To run locally:
```bash
cd frontend
npm start
```

## Form Fields

- Salutation (dropdown): Mr, Mrs, Sir, Dr, Miss, or blank
- First Name (required)
- Last Name (required)
- Date of Birth (calendar, defaults to today)
- Email (required)
- Mobile Number (international format with country selector)
- Permanent Address (required)
- Current Address (required)
- Postcode (required)
- Country (dropdown, defaults to Australia)
- File Upload (Image/PDF, required)
