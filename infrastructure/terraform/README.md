# GroceryOptima High-Level Architecture - Infrastructure

This directory contains the Terraform infrastructure code for deploying the GroceryOptima high-level architecture on AWS. The infrastructure sets up the foundational AWS services required for the multi-agent Bedrock AgentCore system.

## Overview

The infrastructure deploys the following AWS services:
- **IAM Roles & Policies**: For Bedrock AgentCore access and agent development
- **S3 Buckets**: For agent artifacts and Terraform state storage
- **CloudWatch Logs**: For centralized logging of Bedrock operations

Future tasks will extend this to include:
- **VPC & Networking**: Private subnets and security groups
- **RDS PostgreSQL**: Database for agent metadata and user data
- **ElastiCache Redis**: Caching layer for performance optimization
- **OpenSearch**: Vector search for product catalog
- **API Gateway**: WebSocket and REST API communication
- **EKS**: Kubernetes cluster for NextJS frontend
- **Cognito**: User authentication and authorization

## Prerequisites

1. **AWS Account**: Active AWS account with appropriate permissions
2. **Terraform**: Version 1.0 or later installed
3. **AWS CLI**: Configured with credentials for the target account
4. **Bedrock Access**: Ensure Bedrock AgentCore is available in your AWS region

## Quick Start

### 1. Clone and Navigate
```bash
cd infrastructure/terraform
```

### 2. Configure Variables
Create a `terraform.tfvars` file:
```hcl
aws_region = "us-east-1"
environment = "dev"
create_terraform_state_bucket = true
alarm_email = "your-email@example.com"
```

### 3. Initialize Terraform
```bash
terraform init
```

### 4. Plan Infrastructure
```bash
terraform plan
```

### 5. Apply Infrastructure
```bash
terraform apply
```

## Configuration

### Required Variables

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `aws_region` | AWS region for deployment | `us-east-1` | Yes |
| `environment` | Environment name | `dev` | Yes |

### Optional Variables

| Variable | Description | Default | Notes |
|----------|-------------|---------|-------|
| `create_terraform_state_bucket` | Create S3 bucket for Terraform state | `true` | Set to false if using existing bucket |
| `alarm_email` | Email for CloudWatch alarms | `""` | Required for monitoring |
| `enable_encryption` | Enable encryption for resources | `true` | Recommended for production |
| `enable_backup` | Enable automated backups | `true` | Recommended for production |

## Architecture Components

### IAM Setup
- **Bedrock AgentCore Role**: Service role with permissions for Bedrock operations
- **Agent Development Role**: Role for developers to create and manage agents
- **Engineering Group**: IAM group with necessary permissions for the team
- **Policies**: Fine-grained policies following least-privilege principle

### Storage
- **Agent Artifacts Bucket**: S3 bucket for storing agent code, models, and configuration
- **Terraform State Bucket**: S3 bucket for Terraform state management (optional)

### Monitoring
- **CloudWatch Logs**: Centralized logging for Bedrock agent operations
- **Log Retention**: Configurable retention period for cost optimization

## Security Considerations

### IAM Best Practices
- **Service Roles**: Separate roles for service operations vs. development
- **Least Privilege**: Policies grant only necessary permissions
- **Conditional Access**: Engineering role requires specific department tag
- **Role Separation**: Clear separation between service and user roles

### Data Protection
- **Encryption**: All applicable resources use encryption at rest
- **Access Logging**: All access to S3 buckets and IAM operations is logged
- **Network Security**: Future VPC setup will include private subnets and security groups

## Cost Optimization

### Current Resources
- **IAM Roles & Policies**: No cost
- **S3 Buckets**: Pay for storage and requests
- **CloudWatch Logs**: Pay for data ingested and storage

### Cost-Saving Measures
- **Lifecycle Policies**: Automatic deletion of old log data
- **Resource Tagging**: Consistent tagging for cost allocation
- **Auto-Shutdown**: Non-production environments can be configured to auto-shutdown

## Deployment Environments

### Development
```hcl
environment = "dev"
enable_detailed_monitoring = false  # Reduce costs in dev
```

### Staging
```hcl
environment = "staging"
enable_detailed_monitoring = true
alarm_email = "devops@company.com"
```

### Production
```hcl
environment = "prod"
enable_encryption = true
enable_backup = true
enable_detailed_monitoring = true
alarm_email = "alerts@company.com"
```

## Validation

After deployment, validate the setup using these commands:

```bash
# Check IAM roles
aws iam list-roles --query 'Roles[?contains(RoleName, `GroceryOptima`)].RoleName'

# Check S3 buckets
aws s3 ls | grep groceryoptima

# Check CloudWatch logs
aws logs describe-log-groups --log-group-name-prefix /aws/bedrock
```

## Troubleshooting

### Common Issues

1. **Bedrock Not Available**
   - Ensure Bedrock AgentCore is available in your AWS region
   - Check AWS account limits and service quotas

2. **IAM Permission Errors**
   - Verify AWS CLI is configured with appropriate credentials
   - Check if the deploying user has necessary IAM permissions

3. **Terraform State Lock**
   - Use `terraform force-unlock` if state is locked
   - Ensure S3 bucket for state exists and is accessible

### Getting Help

- **AWS Documentation**: [Bedrock AgentCore](https://docs.aws.amazon.com/bedrock/)
- **Terraform AWS Provider**: [Registry](https://registry.terraform.io/providers/hashicorp/aws)
- **Support**: Contact AWS support for service-specific issues

## Next Steps

After completing this infrastructure setup:

1. **Configure AWS CLI** with appropriate credentials
2. **Create additional Terraform files** for VPC, RDS, and other services (future tasks)
3. **Set up monitoring dashboards** in CloudWatch
4. **Configure CI/CD pipelines** for automated deployments
5. **Add team members** to the engineering IAM group

## Contributing

1. Follow the established naming conventions
2. Add appropriate tags to all resources
3. Update this README when adding new components
4. Test changes in development environment first
5. Use `terraform validate` and `terraform plan` before applying changes

---

**Infrastructure Version**: 1.0
**Terraform Version**: >= 1.0
**AWS Provider Version**: ~> 5.0

This infrastructure provides the foundation for the complete GroceryOptima multi-agent system. Future tasks will build upon this base to add the remaining AWS services and agent implementations.
