import json
import boto3
import os
import hmac
import hashlib
import base64

cognito = boto3.client('cognito-idp')
user_pool_id = os.environ['USER_POOL_ID']
client_id = os.environ['CLIENT_ID']

def handler(event, context):
    try:
        body = json.loads(event['body'])
        email = body.get('email')
        password = body.get('password')
        
        # Authenticate with Cognito
        response = cognito.admin_initiate_auth(
            UserPoolId=user_pool_id,
            ClientId=client_id,
            AuthFlow='ADMIN_NO_SRP_AUTH',
            AuthParameters={
                'USERNAME': email,
                'PASSWORD': password
            }
        )
        
        # Get user attributes
        user_info = cognito.admin_get_user(
            UserPoolId=user_pool_id,
            Username=email
        )
        
        user_attributes = {attr['Name']: attr['Value'] for attr in user_info['UserAttributes']}
        
        return {
            'statusCode': 200,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({
                'message': 'Login successful',
                'token': response['AuthenticationResult']['IdToken'],
                'accessToken': response['AuthenticationResult']['AccessToken'],
                'user': {
                    'email': user_attributes.get('email', ''),
                    'firstName': user_attributes.get('given_name', ''),
                    'lastName': user_attributes.get('family_name', '')
                }
            })
        }
        
    except cognito.exceptions.NotAuthorizedException:
        return {
            'statusCode': 401,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({'error': 'Invalid email or password'})
        }
    except cognito.exceptions.UserNotFoundException:
        return {
            'statusCode': 404,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({'error': 'User does not exist. Please register to create a new user.'})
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
