import json
import boto3
import os

dynamodb = boto3.resource('dynamodb')
cognito = boto3.client('cognito-idp')
s3 = boto3.client('s3')
table_name = os.environ['TABLE_NAME']
user_pool_id = os.environ['USER_POOL_ID']
bucket_name = os.environ['BUCKET_NAME']
table = dynamodb.Table(table_name)

def handler(event, context):
    try:
        body = json.loads(event['body'])
        user_id = body.get('id')
        email = body.get('email')
        
        if not user_id or not email:
            return {
                'statusCode': 400,
                'headers': {
                    'Content-Type': 'application/json',
                    'Access-Control-Allow-Origin': '*'
                },
                'body': json.dumps({'error': 'User ID and email are required'})
            }
        
        # Get user data from DynamoDB to check for S3 file
        response = table.get_item(Key={'id': user_id})
        user_data = response.get('Item', {})
        
        # Delete S3 file if exists
        if 'uploadedFileLocation' in user_data and user_data['uploadedFileLocation']:
            try:
                s3_key = user_data['uploadedFileLocation'].split(f'{bucket_name}/')[-1]
                s3.delete_object(Bucket=bucket_name, Key=s3_key)
            except Exception as e:
                print(f"Error deleting S3 file: {str(e)}")
        
        # Delete from DynamoDB
        table.delete_item(Key={'id': user_id})
        
        # Delete from Cognito
        try:
            cognito.admin_delete_user(
                UserPoolId=user_pool_id,
                Username=email
            )
        except Exception as e:
            print(f"Error deleting from Cognito: {str(e)}")
        
        return {
            'statusCode': 200,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({'message': 'User deleted successfully'})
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
