#!/bin/bash

# GroceryOptima Infrastructure Deployment Script
# This script automates the deployment of AWS infrastructure for the high-level architecture

set -euo pipefail

# Configuration
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_NAME="GroceryOptima"
ENVIRONMENT="${1:-dev}"
AWS_REGION="${2:-us-east-1}"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Logging functions
log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check prerequisites
check_prerequisites() {
    log_info "Checking prerequisites..."

    # Check if Terraform is installed
    if ! command -v terraform &> /dev/null; then
        log_error "Terraform is not installed. Please install Terraform 1.0 or later."
        exit 1
    fi

    # Check Terraform version
    TF_VERSION=$(terraform version | head -n 1 | cut -d' ' -f2 | cut -d'v' -f2)
    log_info "Terraform version: $TF_VERSION"

    # Check if AWS CLI is installed
    if ! command -v aws &> /dev/null; then
        log_error "AWS CLI is not installed. Please install AWS CLI."
        exit 1
    fi

    # Check AWS CLI configuration
    if ! aws sts get-caller-identity &> /dev/null; then
        log_error "AWS CLI is not configured. Please run 'aws configure'."
        exit 1
    fi

    log_success "Prerequisites check passed"
}

# Validate configuration
validate_configuration() {
    log_info "Validating configuration..."

    # Check if terraform.tfvars exists
    if [[ ! -f "terraform.tfvars" ]]; then
        log_warning "terraform.tfvars not found. Creating with default values..."
        cat > terraform.tfvars << EOF
aws_region = "${AWS_REGION}"
environment = "${ENVIRONMENT}"
create_terraform_state_bucket = true
EOF
        log_info "Created terraform.tfvars with default values"
    fi

    # Validate Terraform configuration
    log_info "Running terraform validate..."
    terraform validate

    log_success "Configuration validation passed"
}

# Initialize Terraform
initialize_terraform() {
    log_info "Initializing Terraform..."

    # Initialize Terraform
    terraform init -upgrade

    log_success "Terraform initialized successfully"
}

# Plan infrastructure changes
plan_infrastructure() {
    log_info "Planning infrastructure changes..."

    # Generate plan
    terraform plan -var-file="terraform.tfvars" -out=tfplan

    log_success "Infrastructure plan generated successfully"
}

# Deploy infrastructure
deploy_infrastructure() {
    log_info "Deploying infrastructure..."

    # Apply the plan
    terraform apply tfplan

    log_success "Infrastructure deployed successfully"
}

# Validate deployment
validate_deployment() {
    log_info "Validating deployment..."

    # Get outputs
    log_info "Retrieving deployment outputs..."
    terraform output -json > deployment_outputs.json

    # Validate key resources
    log_info "Validating IAM roles..."
    aws iam list-roles --query 'Roles[?contains(RoleName, `GroceryOptima`)].RoleName' --output table

    log_info "Validating S3 buckets..."
    aws s3 ls | grep groceryoptima || log_warning "No S3 buckets found (this is normal if bucket creation is disabled)"

    log_info "Validating CloudWatch logs..."
    aws logs describe-log-groups --log-group-name-prefix /aws/bedrock --query 'logGroups[*].logGroupName' --output table

    log_success "Deployment validation completed"
}

# Generate summary report
generate_report() {
    log_info "Generating deployment report..."

    # Create deployment report
    cat > deployment_report.md << EOF
# GroceryOptima Infrastructure Deployment Report

## Deployment Summary
- **Environment**: ${ENVIRONMENT}
- **Region**: ${AWS_REGION}
- **Date**: $(date)
- **Status**: ✅ Successfully Deployed

## Resources Created

### IAM Resources
- Bedrock AgentCore Service Role
- Agent Development Role
- Engineering IAM Group
- Associated Policies

### Storage Resources
- Agent Artifacts S3 Bucket
- Terraform State S3 Bucket (if enabled)

### Monitoring Resources
- CloudWatch Log Group for Bedrock operations

## Next Steps

1. **Configure AWS CLI** with appropriate credentials for team members
2. **Add users to the engineering IAM group**:
   \`\`\`bash
   aws iam add-user-to-group --user-name <username> --group-name GroceryOptima-Engineering-${ENVIRONMENT}
   \`\`\`

3. **Set up monitoring dashboards** in CloudWatch Console
4. **Configure additional infrastructure** (VPC, RDS, etc.) in future tasks
5. **Begin agent development** using the established IAM roles

## Validation Commands

Run these commands to verify the deployment:

\`\`\`bash
# Check IAM roles
aws iam list-roles --query 'Roles[?contains(RoleName, \`GroceryOptima\`)].RoleName'

# Check S3 buckets
aws s3 ls | grep groceryoptima

# Check CloudWatch logs
aws logs describe-log-groups --log-group-name-prefix /aws/bedrock
\`\`\`

## Important Notes

- **Cost Monitoring**: Monitor AWS costs regularly, especially S3 and CloudWatch usage
- **Security**: The engineering IAM group requires users to have the 'Department=Engineering' tag
- **Backup**: Regular backups are not yet configured (will be added in future tasks)
- **Scaling**: Auto-scaling is not yet configured (will be added in future tasks)

EOF

    log_success "Deployment report generated: deployment_report.md"
}

# Cleanup function
cleanup() {
    log_info "Cleaning up temporary files..."
    rm -f tfplan deployment_outputs.json
    log_info "Cleanup completed"
}

# Main deployment function
main() {
    log_info "Starting GroceryOptima infrastructure deployment..."
    log_info "Environment: ${ENVIRONMENT}"
    log_info "Region: ${AWS_REGION}"

    # Navigate to script directory
    cd "$SCRIPT_DIR"

    # Run deployment steps
    check_prerequisites
    validate_configuration
    initialize_terraform
    plan_infrastructure

    # Ask for confirmation before deploying
    read -p "Do you want to proceed with deployment? (y/N): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        log_info "Deployment cancelled by user"
        exit 0
    fi

    deploy_infrastructure
    validate_deployment
    generate_report
    cleanup

    log_success "🎉 GroceryOptima infrastructure deployment completed successfully!"
    log_info "Check deployment_report.md for detailed information"
}

# Error handling
trap 'log_error "Deployment failed at line $LINENO"; cleanup; exit 1' ERR

# Help function
show_help() {
    cat << EOF
GroceryOptima Infrastructure Deployment Script

Usage: $0 [environment] [region]

Arguments:
    environment    Environment name (dev, staging, prod) - default: dev
    region        AWS region - default: us-east-1

Examples:
    $0 dev us-east-1          # Deploy to dev environment in us-east-1
    $0 staging eu-west-1      # Deploy to staging in eu-west-1
    $0 prod                   # Deploy to prod using default region

Prerequisites:
    - Terraform 1.0+ installed
    - AWS CLI configured
    - Appropriate AWS permissions
    - terraform.tfvars configured (optional)

EOF
}

# Main script logic
if [[ "${1:-}" == "--help" ]] || [[ "${1:-}" == "-h" ]]; then
    show_help
    exit 0
fi

main "$@"
