from aws_cdk import (
    Stack,
    Size,
    aws_ec2 as ec2,
    aws_lambda as lambda_,
    aws_dynamodb as dynamodb,
    aws_s3 as s3,
    aws_apigateway as apigateway,
    aws_cloudfront as cloudfront,
    aws_cloudfront_origins as origins,
    aws_cognito as cognito,
    aws_iam,
    RemovalPolicy,
    CfnOutput,
)
from constructs import Construct

class MySimpleRegistrationPortal(Stack):

    def __init__(self, scope: Construct, construct_id: str, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)
        
        # vpc = ec2.Vpc.from_lookup(self, "VPC", vpc_id="vpc-0db5ea28096e86ecf")
        
        # sg = ec2.SecurityGroup.from_security_group_id(self, "SG", "sg-0d40eec39d45912bb")
        
        # instance = ec2.Instance(self, "Instance",
        #     instance_type=ec2.InstanceType.of(ec2.InstanceClass.T3, ec2.InstanceSize.MEDIUM),
        #     machine_image=ec2.MachineImage.latest_windows(ec2.WindowsVersion.WINDOWS_SERVER_2022_ENGLISH_FULL_BASE),
        #     vpc=vpc,
        #     security_group=sg,
        #     vpc_subnets=ec2.SubnetSelection(subnet_type=ec2.SubnetType.PRIVATE_WITH_EGRESS),
        #     availability_zone=vpc.availability_zones[0],
        #     block_devices=[
        #         ec2.BlockDevice(
        #             device_name="/dev/sda1",
        #             volume=ec2.BlockDeviceVolume.ebs(35, encrypted=True, delete_on_termination=False)
        #         )
        #     ]
        # )
        
        # volume = ec2.Volume(self, "DataVolume",
        #     availability_zone=vpc.availability_zones[0],
        #     size=Size.gibibytes(55),
        #     encrypted=True,
        #     removal_policy=RemovalPolicy.RETAIN
        # )
        
        # ec2.CfnVolumeAttachment(self, "VolumeAttachment",
        #     instance_id=instance.instance_id,
        #     volume_id=volume.volume_id,
        #     device="xvdf"
        # )
        
        # table = dynamodb.Table(self, "Table",
        #     partition_key=dynamodb.Attribute(name="id", type=dynamodb.AttributeType.STRING)
        # )
        
        # DynamoDB table for registration data
        registration_table = dynamodb.Table(self, "RegistrationTable",
            partition_key=dynamodb.Attribute(name="id", type=dynamodb.AttributeType.STRING),
            removal_policy=RemovalPolicy.DESTROY
        )
        
        # Cognito User Pool
        user_pool = cognito.UserPool(self, "UserPool",
            user_pool_name="RegistrationUserPool",
            self_sign_up_enabled=False,
            sign_in_aliases=cognito.SignInAliases(email=True),
            auto_verify=cognito.AutoVerifiedAttrs(email=True),
            standard_attributes=cognito.StandardAttributes(
                email=cognito.StandardAttribute(required=True, mutable=True),
                given_name=cognito.StandardAttribute(required=True, mutable=True),
                family_name=cognito.StandardAttribute(required=True, mutable=True)
            ),
            password_policy=cognito.PasswordPolicy(
                min_length=8,
                require_lowercase=True,
                require_uppercase=True,
                require_digits=True,
                require_symbols=False
            ),
            removal_policy=RemovalPolicy.DESTROY
        )
        
        user_pool_client = user_pool.add_client("AppClient",
            auth_flows=cognito.AuthFlow(
                admin_user_password=True,
                user_password=True
            ),
            generate_secret=False
        )
        
        bucket = s3.Bucket(self, "UploadBucket",
            encryption=s3.BucketEncryption.S3_MANAGED,
            removal_policy=RemovalPolicy.DESTROY,
            auto_delete_objects=True
        )
        
        registration_lambda = lambda_.Function(self, "RegistrationFunction",
            runtime=lambda_.Runtime.PYTHON_3_12,
            handler="registration.handler",
            code=lambda_.Code.from_asset("src/lambda/registration"),
            environment={
                "BUCKET_NAME": bucket.bucket_name,
                "TABLE_NAME": registration_table.table_name,
                "USER_POOL_ID": user_pool.user_pool_id
            }
        )
        
        bucket.grant_write(registration_lambda)
        registration_table.grant_write_data(registration_lambda)
        user_pool.grant(registration_lambda, "cognito-idp:AdminCreateUser", "cognito-idp:AdminSetUserPassword")
        
        # Login Lambda
        login_lambda = lambda_.Function(self, "LoginFunction",
            runtime=lambda_.Runtime.PYTHON_3_12,
            handler="login.handler",
            code=lambda_.Code.from_asset("src/lambda/login"),
            environment={
                "USER_POOL_ID": user_pool.user_pool_id,
                "CLIENT_ID": user_pool_client.user_pool_client_id
            }
        )
        user_pool.grant(login_lambda, "cognito-idp:AdminInitiateAuth", "cognito-idp:AdminGetUser")
        
        # Reset Password Lambda
        reset_lambda = lambda_.Function(self, "ResetPasswordFunction",
            runtime=lambda_.Runtime.PYTHON_3_12,
            handler="reset.handler",
            code=lambda_.Code.from_asset("src/lambda/reset-password"),
            environment={
                "USER_POOL_ID": user_pool.user_pool_id,
                "CLIENT_ID": user_pool_client.user_pool_client_id
            }
        )
        
        # Fetch All Users Lambda
        fetch_all_users_lambda = lambda_.Function(self, "FetchAllUsersFunction",
            runtime=lambda_.Runtime.PYTHON_3_12,
            handler="fetchAllUsers.handler",
            code=lambda_.Code.from_asset("src/lambda/fetchAllUsers"),
            environment={
                "TABLE_NAME": registration_table.table_name
            }
        )
        registration_table.grant_read_data(fetch_all_users_lambda)
        
        # Delete User Lambda
        delete_user_lambda = lambda_.Function(self, "DeleteUserFunction",
            runtime=lambda_.Runtime.PYTHON_3_12,
            handler="deleteUser.handler",
            code=lambda_.Code.from_asset("src/lambda/deleteUser"),
            environment={
                "TABLE_NAME": registration_table.table_name,
                "USER_POOL_ID": user_pool.user_pool_id,
                "BUCKET_NAME": bucket.bucket_name
            }
        )
        registration_table.grant_read_write_data(delete_user_lambda)
        bucket.grant_delete(delete_user_lambda)
        user_pool.grant(delete_user_lambda, "cognito-idp:AdminDeleteUser")
        
        # Get Presigned URL Lambda
        presigned_url_lambda = lambda_.Function(self, "GetPresignedUrlFunction",
            runtime=lambda_.Runtime.PYTHON_3_12,
            handler="getPresignedUrl.handler",
            code=lambda_.Code.from_asset("src/lambda/getPresignedUrl")
        )
        bucket.grant_read(presigned_url_lambda)
        
        # Update User Lambda
        update_user_lambda = lambda_.Function(self, "UpdateUserFunction",
            runtime=lambda_.Runtime.PYTHON_3_12,
            handler="updateUser.handler",
            code=lambda_.Code.from_asset("src/lambda/updateUser"),
            environment={
                "TABLE_NAME": registration_table.table_name,
                "USER_POOL_ID": user_pool.user_pool_id
            }
        )
        registration_table.grant_read_write_data(update_user_lambda)
        user_pool.grant(update_user_lambda, "cognito-idp:AdminUpdateUserAttributes")
        
        api = apigateway.RestApi(self, "RegistrationApi",
            rest_api_name="Registration API",
            default_cors_preflight_options=apigateway.CorsOptions(
                allow_origins=["*"],
                allow_methods=["GET", "POST", "OPTIONS"],
                allow_headers=["Content-Type"]
            )
        )
        
        api.root.add_method("POST", apigateway.LambdaIntegration(registration_lambda))
        
        # API routes
        login_resource = api.root.add_resource("login")
        login_resource.add_method("POST", apigateway.LambdaIntegration(login_lambda))
        
        reset_resource = api.root.add_resource("reset-password")
        reset_resource.add_method("POST", apigateway.LambdaIntegration(reset_lambda))
        
        fetch_all_users_resource = api.root.add_resource("fetchAllUsers")
        fetch_all_users_resource.add_method("GET", apigateway.LambdaIntegration(fetch_all_users_lambda))
        
        delete_user_resource = api.root.add_resource("deleteUser")
        delete_user_resource.add_method("POST", apigateway.LambdaIntegration(delete_user_lambda))
        
        presigned_url_resource = api.root.add_resource("getPresignedUrl")
        presigned_url_resource.add_method("GET", apigateway.LambdaIntegration(presigned_url_lambda))
        
        update_user_resource = api.root.add_resource("updateUser")
        update_user_resource.add_method("POST", apigateway.LambdaIntegration(update_user_lambda))
        
        # S3 bucket for React frontend
        frontend_bucket = s3.Bucket(self, "FrontendBucket",
            removal_policy=RemovalPolicy.DESTROY,
            auto_delete_objects=True
        )
        
        # Create Origin Access Control
        cfn_oac = cloudfront.CfnOriginAccessControl(self, "OAC",
            origin_access_control_config=cloudfront.CfnOriginAccessControl.OriginAccessControlConfigProperty(
                name="FrontendOAC",
                origin_access_control_origin_type="s3",
                signing_behavior="always",
                signing_protocol="sigv4"
            )
        )
        
        # CloudFront distribution
        cfn_distribution = cloudfront.CfnDistribution(self, "Distribution",
            distribution_config=cloudfront.CfnDistribution.DistributionConfigProperty(
                enabled=True,
                default_root_object="index.html",
                origins=[cloudfront.CfnDistribution.OriginProperty(
                    id="S3Origin",
                    domain_name=frontend_bucket.bucket_regional_domain_name,
                    origin_access_control_id=cfn_oac.attr_id,
                    s3_origin_config=cloudfront.CfnDistribution.S3OriginConfigProperty(
                        origin_access_identity=""
                    )
                )],
                default_cache_behavior=cloudfront.CfnDistribution.DefaultCacheBehaviorProperty(
                    target_origin_id="S3Origin",
                    viewer_protocol_policy="redirect-to-https",
                    allowed_methods=["GET", "HEAD"],
                    cached_methods=["GET", "HEAD"],
                    forwarded_values=cloudfront.CfnDistribution.ForwardedValuesProperty(
                        query_string=False,
                        cookies=cloudfront.CfnDistribution.CookiesProperty(forward="none")
                    ),
                    compress=True
                ),
                custom_error_responses=[
                    cloudfront.CfnDistribution.CustomErrorResponseProperty(
                        error_code=404,
                        response_code=200,
                        response_page_path="/index.html"
                    ),
                    cloudfront.CfnDistribution.CustomErrorResponseProperty(
                        error_code=403,
                        response_code=200,
                        response_page_path="/index.html"
                    )
                ]
            )
        )
        
        # Add bucket policy for CloudFront OAC
        frontend_bucket.add_to_resource_policy(
            aws_iam.PolicyStatement(
                actions=["s3:GetObject"],
                resources=[frontend_bucket.arn_for_objects("*")],
                principals=[aws_iam.ServicePrincipal("cloudfront.amazonaws.com")],
                conditions={
                    "StringEquals": {
                        "AWS:SourceArn": f"arn:aws:cloudfront::{self.account}:distribution/{cfn_distribution.ref}"
                    }
                }
            )
        )
        
        CfnOutput(self, "ApiURL", value=api.url)
        CfnOutput(self, "FrontendURL", value=f"https://{cfn_distribution.attr_domain_name}")
        CfnOutput(self, "BucketName", value=frontend_bucket.bucket_name)
        CfnOutput(self, "UserPoolId", value=user_pool.user_pool_id)
