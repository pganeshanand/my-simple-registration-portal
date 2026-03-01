import json
import boto3
import base64
import os
from datetime import datetime
import uuid

s3 = boto3.client('s3')
dynamodb = boto3.resource('dynamodb')
cognito = boto3.client('cognito-idp')
bucket_name = os.environ['BUCKET_NAME']
table_name = os.environ['TABLE_NAME']
user_pool_id = os.environ['USER_POOL_ID']
table = dynamodb.Table(table_name)

def handler(event, context):
    try:
        body = json.loads(event['body'])
        
        # Generate unique ID
        registration_id = str(uuid.uuid4())
        email = body.get('email')
        password = body.get('password')
        
        # Create Cognito user
        try:
            cognito_response = cognito.admin_create_user(
                UserPoolId=user_pool_id,
                Username=email,
                UserAttributes=[
                    {'Name': 'email', 'Value': email},
                    {'Name': 'email_verified', 'Value': 'true'},
                    {'Name': 'given_name', 'Value': body.get('firstName', '')},
                    {'Name': 'family_name', 'Value': body.get('lastName', '')}
                ],
                TemporaryPassword=password,
                MessageAction='SUPPRESS'
            )
            
            # Set permanent password
            cognito.admin_set_user_password(
                UserPoolId=user_pool_id,
                Username=email,
                Password=password,
                Permanent=True
            )
            
            cognito_user_sub = cognito_response['User']['Username']
            
        except cognito.exceptions.UsernameExistsException:
            return {
                'statusCode': 400,
                'headers': {
                    'Content-Type': 'application/json',
                    'Access-Control-Allow-Origin': '*'
                },
                'body': json.dumps({'error': 'User with this email already exists'})
            }
        except Exception as e:
            return {
                'statusCode': 500,
                'headers': {
                    'Content-Type': 'application/json',
                    'Access-Control-Allow-Origin': '*'
                },
                'body': json.dumps({'error': f'Cognito error: {str(e)}'})
            }
        
        # Extract file data if provided
        s3_key = None
        file_name = body.get('fileName')
        if body.get('file') and file_name:
            file_content = base64.b64decode(body['file'])
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            s3_key = f"uploads/{timestamp}_{file_name}"
            
            # Upload file to S3
            s3.put_object(
                Bucket=bucket_name,
                Key=s3_key,
                Body=file_content,
                ContentType='application/octet-stream'
            )
        
        # Prepare DynamoDB item
        item = {
            'id': registration_id,
            'cognitoUserId': cognito_user_sub,
            'salutation': body.get('salutation', ''),
            'firstName': body.get('firstName'),
            'lastName': body.get('lastName'),
            'dateOfBirth': body.get('dateOfBirth'),
            'email': email,
            'mobileNumber': body.get('mobileNumber'),
            'permanentAddress': body.get('permanentAddress'),
            'currentAddress': body.get('currentAddress'),
            'postcode': body.get('postcode'),
            'country': body.get('country'),
            'registrationDate': datetime.now().isoformat()
        }
        
        if s3_key:
            item['uploadedFileLocation'] = f"s3://{bucket_name}/{s3_key}"
            item['fileName'] = file_name
        
        # Save to DynamoDB
        table.put_item(Item=item)
        
        return {
            'statusCode': 200,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*',
                'Access-Control-Allow-Headers': 'Content-Type',
                'Access-Control-Allow-Methods': 'POST,OPTIONS'
            },
            'body': json.dumps({
                'message': 'Registration successful',
                'registrationId': registration_id,
                'fileLocation': f"s3://{bucket_name}/{s3_key}" if s3_key else None
            })
        }
        
    except Exception as e:
        return {
            'statusCode': 500,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({'error': str(e)})
        }
