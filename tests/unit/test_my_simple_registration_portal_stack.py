import aws_cdk as core
import aws_cdk.assertions as assertions

from my_simple_registration_portal.my_simple_registration_portal_stack import MySimpleRegistrationPortal

def test_dynamodb_table_created():
    app = core.App()
    stack = MySimpleRegistrationPortal(app, "test-stack")
    template = assertions.Template.from_stack(stack)
    
    template.has_resource_properties("AWS::DynamoDB::Table", {
        "KeySchema": [{"AttributeName": "id", "KeyType": "HASH"}]
    })

def test_cognito_user_pool_created():
    app = core.App()
    stack = MySimpleRegistrationPortal(app, "test-stack")
    template = assertions.Template.from_stack(stack)
    
    template.resource_count_is("AWS::Cognito::UserPool", 1)

def test_lambda_functions_created():
    app = core.App()
    stack = MySimpleRegistrationPortal(app, "test-stack")
    template = assertions.Template.from_stack(stack)
    
    template.resource_count_is("AWS::Lambda::Function", 8)

def test_api_gateway_created():
    app = core.App()
    stack = MySimpleRegistrationPortal(app, "test-stack")
    template = assertions.Template.from_stack(stack)
    
    template.resource_count_is("AWS::ApiGateway::RestApi", 1)

def test_s3_buckets_created():
    app = core.App()
    stack = MySimpleRegistrationPortal(app, "test-stack")
    template = assertions.Template.from_stack(stack)
    
    template.resource_count_is("AWS::S3::Bucket", 2)

def test_cloudfront_distribution_created():
    app = core.App()
    stack = MySimpleRegistrationPortal(app, "test-stack")
    template = assertions.Template.from_stack(stack)
    
    template.resource_count_is("AWS::CloudFront::Distribution", 1)

def test_cloudfront_oac_created():
    app = core.App()
    stack = MySimpleRegistrationPortal(app, "test-stack")
    template = assertions.Template.from_stack(stack)
    
    template.resource_count_is("AWS::CloudFront::OriginAccessControl", 1)
