import json
import boto3
import os

dynamodb = boto3.resource('dynamodb')
cognito = boto3.client('cognito-idp')
table = dynamodb.Table(os.environ['TABLE_NAME'])
user_pool_id = os.environ['USER_POOL_ID']

def handler(event, context):
    try:
        body = json.loads(event['body'])
        user_id = body.get('id')
        first_name = body.get('firstName')
        last_name = body.get('lastName')
        mobile_number = body.get('mobileNumber')
        country = body.get('country')
        date_of_birth = body.get('dateOfBirth')
        email = body.get('email')
        
        # Update DynamoDB
        update_expression = "SET firstName = :fn, lastName = :ln, mobileNumber = :mn, country = :c"
        expression_values = {
            ':fn': first_name,
            ':ln': last_name,
            ':mn': mobile_number,
            ':c': country
        }
        
        if date_of_birth:
            update_expression += ", dateOfBirth = :dob"
            expression_values[':dob'] = date_of_birth
        
        table.update_item(
            Key={'id': user_id},
            UpdateExpression=update_expression,
            ExpressionAttributeValues=expression_values
        )
        
        # Update Cognito attributes
        cognito.admin_update_user_attributes(
            UserPoolId=user_pool_id,
            Username=email,
            UserAttributes=[
                {'Name': 'given_name', 'Value': first_name},
                {'Name': 'family_name', 'Value': last_name}
            ]
        )
        
        return {
            'statusCode': 200,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({'message': 'User updated successfully'})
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
