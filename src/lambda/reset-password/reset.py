import json
import boto3
import os

cognito = boto3.client('cognito-idp')
user_pool_id = os.environ['USER_POOL_ID']

def handler(event, context):
    try:
        body = json.loads(event['body'])
        email = body.get('email')
        code = body.get('code')
        new_password = body.get('newPassword')
        
        # If only email is provided, trigger forgot password flow
        if email and not code and not new_password:
            cognito.forgot_password(
                ClientId=os.environ['CLIENT_ID'],
                Username=email
            )
            
            return {
                'statusCode': 200,
                'headers': {
                    'Content-Type': 'application/json',
                    'Access-Control-Allow-Origin': '*'
                },
                'body': json.dumps({
                    'message': 'Password reset code sent to email'
                })
            }
        
        # If code and new password provided, confirm password reset
        if email and code and new_password:
            cognito.confirm_forgot_password(
                ClientId=os.environ['CLIENT_ID'],
                Username=email,
                ConfirmationCode=code,
                Password=new_password
            )
            
            return {
                'statusCode': 200,
                'headers': {
                    'Content-Type': 'application/json',
                    'Access-Control-Allow-Origin': '*'
                },
                'body': json.dumps({
                    'message': 'Password reset successful'
                })
            }
        
        return {
            'statusCode': 400,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({'error': 'Invalid request'})
        }
        
    except cognito.exceptions.UserNotFoundException:
        return {
            'statusCode': 404,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({'error': 'User not found'})
        }
    except cognito.exceptions.CodeMismatchException:
        return {
            'statusCode': 400,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({'error': 'Invalid verification code'})
        }
    except cognito.exceptions.ExpiredCodeException:
        return {
            'statusCode': 400,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({'error': 'Verification code expired'})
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
