# GroceryOptima High-Level Architecture - Infrastructure as Code
# AWS Bedrock AgentCore Setup with Multi-Agent Architecture

terraform {
  required_version = ">= 1.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }

  # Backend configuration for state management
  backend "s3" {
    bucket = "groceryoptima-terraform-state"
    key    = "high-level-architecture/terraform.tfstate"
    region = var.aws_region
  }
}

# AWS Provider Configuration
provider "aws" {
  region = var.aws_region

  default_tags {
    tags = {
      Project     = "GroceryOptima"
      Environment = var.environment
      ManagedBy   = "Terraform"
      Component   = "HighLevelArchitecture"
    }
  }
}

# Data source for current AWS account
data "aws_caller_identity" "current" {}

# Data source for available AWS regions
data "aws_regions" "available" {
  filter {
    name   = "opt-in-status"
    values = ["opt-in-not-required"]
  }
}

# IAM Policy for Bedrock AgentCore Access
resource "aws_iam_policy" "bedrock_agent_core_policy" {
  name        = "GroceryOptima-BedrockAgentCore-Policy-${var.environment}"
  description = "IAM policy for Bedrock AgentCore access and agent management"

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "bedrock:*",
          "bedrock-agent:*",
          "bedrock-agent-runtime:*"
        ]
        Resource = "*"
      },
      {
        Effect = "Allow"
        Action = [
          "iam:CreateRole",
          "iam:GetRole",
          "iam:PassRole",
          "iam:AttachRolePolicy",
          "iam:DetachRolePolicy"
        ]
        Resource = "arn:aws:iam::${data.aws_caller_identity.current.account_id}:role/GroceryOptima-Agent-*"
      },
      {
        Effect = "Allow"
        Action = [
          "logs:CreateLogGroup",
          "logs:CreateLogStream",
          "logs:PutLogEvents",
          "logs:DescribeLogGroups"
        ]
        Resource = "arn:aws:logs:${var.aws_region}:${data.aws_caller_identity.current.account_id}:log-group:/aws/bedrock/*"
      },
      {
        Effect = "Allow"
        Action = [
          "cloudwatch:PutMetricData",
          "cloudwatch:GetMetricData",
          "cloudwatch:ListMetrics"
        ]
        Resource = "*"
      }
    ]
  })
}

# IAM Role for Bedrock AgentCore Service
resource "aws_iam_role" "bedrock_agent_core_role" {
  name = "GroceryOptima-BedrockAgentCore-Role-${var.environment}"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Action = "sts:AssumeRole"
        Effect = "Allow"
        Principal = {
          Service = "bedrock.amazonaws.com"
        }
      }
    ]
  })

  tags = {
    Description = "Service role for Bedrock AgentCore operations"
  }
}

# Attach Bedrock policy to the role
resource "aws_iam_role_policy_attachment" "bedrock_policy_attachment" {
  role       = aws_iam_role.bedrock_agent_core_role.name
  policy_arn = aws_iam_policy.bedrock_agent_core_policy.arn
}

# IAM Policy for Agent Development and Deployment
resource "aws_iam_policy" "agent_development_policy" {
  name        = "GroceryOptima-AgentDevelopment-Policy-${var.environment}"
  description = "IAM policy for agent development, deployment, and management"

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "bedrock:CreateAgent",
          "bedrock:UpdateAgent",
          "bedrock:DeleteAgent",
          "bedrock:GetAgent",
          "bedrock:ListAgents"
        ]
        Resource = "arn:aws:bedrock:${var.aws_region}:${data.aws_caller_identity.current.account_id}:agent/*"
      },
      {
        Effect = "Allow"
        Action = [
          "bedrock:CreateAgentActionGroup",
          "bedrock:UpdateAgentActionGroup",
          "bedrock:DeleteAgentActionGroup"
        ]
        Resource = "arn:aws:bedrock:${var.aws_region}:${data.aws_caller_identity.current.account_id}:agent/*/action-group/*"
      },
      {
        Effect = "Allow"
        Action = [
          "bedrock:PrepareAgent",
          "bedrock:InvokeAgent"
        ]
        Resource = "*"
      },
      {
        Effect = "Allow"
        Action = [
          "s3:GetObject",
          "s3:PutObject",
          "s3:DeleteObject"
        ]
        Resource = "arn:aws:s3:::groceryoptima-agent-artifacts-${var.environment}/*"
      },
      {
        Effect = "Allow"
        Action = [
          "lambda:CreateFunction",
          "lambda:UpdateFunctionCode",
          "lambda:DeleteFunction",
          "lambda:InvokeFunction"
        ]
        Resource = "arn:aws:lambda:${var.aws_region}:${data.aws_caller_identity.current.account_id}:function:GroceryOptima-Agent-*"
      }
    ]
  })
}

# IAM Role for Agent Development
resource "aws_iam_role" "agent_development_role" {
  name = "GroceryOptima-AgentDevelopment-Role-${var.environment}"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Action = "sts:AssumeRole"
        Effect = "Allow"
        Principal = {
          AWS = "arn:aws:iam::${data.aws_caller_identity.current.account_id}:user/*"
        }
        Condition = {
          StringLike = {
            "aws:PrincipalTag/Department" = "Engineering"
          }
        }
      }
    ]
  })

  tags = {
    Description = "Role for agent development and deployment operations"
  }
}

# Attach agent development policy
resource "aws_iam_role_policy_attachment" "agent_development_policy_attachment" {
  role       = aws_iam_role.agent_development_role.name
  policy_arn = aws_iam_policy.agent_development_policy.arn
}

# IAM Group for Engineering Team
resource "aws_iam_group" "engineering_group" {
  name = "GroceryOptima-Engineering-${var.environment}"
}

# Attach policies to engineering group
resource "aws_iam_group_policy_attachment" "engineering_bedrock_policy" {
  group      = aws_iam_group.engineering_group.name
  policy_arn = aws_iam_policy.bedrock_agent_core_policy.arn
}

resource "aws_iam_group_policy_attachment" "engineering_development_policy" {
  group      = aws_iam_group.engineering_group.name
  policy_arn = aws_iam_policy.agent_development_policy.arn
}

# S3 Bucket for Agent Artifacts
resource "aws_s3_bucket" "agent_artifacts" {
  bucket = "groceryoptima-agent-artifacts-${var.environment}"

  tags = {
    Description = "S3 bucket for storing agent artifacts, models, and configuration"
  }
}

# Enable versioning for the S3 bucket
resource "aws_s3_bucket_versioning" "agent_artifacts_versioning" {
  bucket = aws_s3_bucket.agent_artifacts.id
  versioning_configuration {
    status = "Enabled"
  }
}

# S3 Bucket for Terraform State (if not using existing)
resource "aws_s3_bucket" "terraform_state" {
  count  = var.create_terraform_state_bucket ? 1 : 0
  bucket = "groceryoptima-terraform-state"

  tags = {
    Description = "S3 bucket for Terraform state management"
  }
}

# CloudWatch Log Group for Bedrock Operations
resource "aws_cloudwatch_log_group" "bedrock_logs" {
  name              = "/aws/bedrock/agents"
  retention_in_days = var.bedrock_log_retention_days

  tags = {
    Description = "Log group for Bedrock agent operations and debugging"
  }
}

# ========================================
# NETWORKING - VPC, SUBNETS, SECURITY
# ========================================

# VPC for GroceryOptima
resource "aws_vpc" "main" {
  cidr_block           = var.vpc_cidr
  enable_dns_hostnames = true
  enable_dns_support   = true

  tags = {
    Name = "groceryoptima-vpc-${var.environment}"
    Purpose = "Main VPC for GroceryOptima multi-agent architecture"
  }
}

# Internet Gateway
resource "aws_internet_gateway" "main" {
  vpc_id = aws_vpc.main.id

  tags = {
    Name = "groceryoptima-igw-${var.environment}"
  }
}

# Availability Zones Data
data "aws_availability_zones" "available" {
  state = "available"

  filter {
    name   = "opt-in-status"
    values = ["opt-in-not-required"]
  }
}

# Determine availability zones to use
locals {
  availability_zones = length(var.availability_zones) > 0 ? var.availability_zones : slice(data.aws_availability_zones.available.names, 0, 3)
}

# Public Subnets (for ALB, NAT Gateways)
resource "aws_subnet" "public" {
  count                   = length(local.availability_zones)
  vpc_id                  = aws_vpc.main.id
  cidr_block              = cidrsubnet(var.vpc_cidr, 8, count.index)
  availability_zone       = local.availability_zones[count.index]
  map_public_ip_on_launch = true

  tags = {
    Name = "groceryoptima-public-${local.availability_zones[count.index]}-${var.environment}"
    Type = "Public"
  }
}

# Private Subnets (for application and data services)
resource "aws_subnet" "private" {
  count             = length(local.availability_zones)
  vpc_id            = aws_vpc.main.id
  cidr_block        = cidrsubnet(var.vpc_cidr, 8, count.index + 10)
  availability_zone = local.availability_zones[count.index]

  tags = {
    Name = "groceryoptima-private-${local.availability_zones[count.index]}-${var.environment}"
    Type = "Private"
  }
}

# Database Subnets (isolated for RDS)
resource "aws_subnet" "database" {
  count             = length(local.availability_zones)
  vpc_id            = aws_vpc.main.id
  cidr_block        = cidrsubnet(var.vpc_cidr, 8, count.index + 20)
  availability_zone = local.availability_zones[count.index]

  tags = {
    Name = "groceryoptima-database-${local.availability_zones[count.index]}-${var.environment}"
    Type = "Database"
  }
}

# Elasticache Subnets (for Redis cluster)
resource "aws_subnet" "elasticache" {
  count             = length(local.availability_zones)
  vpc_id            = aws_vpc.main.id
  cidr_block        = cidrsubnet(var.vpc_cidr, 8, count.index + 30)
  availability_zone = local.availability_zones[count.index]

  tags = {
    Name = "groceryoptima-elasticache-${local.availability_zones[count.index]}-${var.environment}"
    Type = "ElastiCache"
  }
}

# Route Tables
resource "aws_route_table" "public" {
  vpc_id = aws_vpc.main.id

  route {
    cidr_block = "0.0.0.0/0"
    gateway_id = aws_internet_gateway.main.id
  }

  tags = {
    Name = "groceryoptima-public-rt-${var.environment}"
  }
}

resource "aws_route_table" "private" {
  count  = length(local.availability_zones)
  vpc_id = aws_vpc.main.id

  dynamic "route" {
    for_each = var.enable_nat_gateway ? [1] : []
    content {
      cidr_block     = "0.0.0.0/0"
      nat_gateway_id = aws_nat_gateway.main[route.key].id
    }
  }

  tags = {
    Name = "groceryoptima-private-rt-${local.availability_zones[count.index]}-${var.environment}"
  }
}

# Route Table Associations
resource "aws_route_table_association" "public" {
  count          = length(aws_subnet.public)
  subnet_id      = aws_subnet.public[count.index].id
  route_table_id = aws_route_table.public.id
}

resource "aws_route_table_association" "private" {
  count          = length(aws_subnet.private)
  subnet_id      = aws_subnet.private[count.index].id
  route_table_id = aws_route_table.private[count.index].id
}

resource "aws_route_table_association" "database" {
  count          = length(aws_subnet.database)
  subnet_id      = aws_subnet.database[count.index].id
  route_table_id = aws_route_table.private[count.index].id
}

resource "aws_route_table_association" "elasticache" {
  count          = length(aws_subnet.elasticache)
  subnet_id      = aws_subnet.elasticache[count.index].id
  route_table_id = aws_route_table.private[count.index].id
}

# NAT Gateways (conditionally created)
resource "aws_eip" "nat" {
  count = var.enable_nat_gateway ? length(local.availability_zones) : 0
  vpc   = true

  tags = {
    Name = "groceryoptima-nat-eip-${local.availability_zones[count.index]}-${var.environment}"
  }
}

resource "aws_nat_gateway" "main" {
  count         = var.enable_nat_gateway ? length(local.availability_zones) : 0
  allocation_id = aws_eip.nat[count.index].id
  subnet_id     = aws_subnet.public[count.index].id

  tags = {
    Name = "groceryoptima-nat-${local.availability_zones[count.index]}-${var.environment}"
  }

  depends_on = [aws_internet_gateway.main]
}

# ========================================
# SECURITY GROUPS
# ========================================

# Security Group for Application Load Balancer
resource "aws_security_group" "alb" {
  name_prefix = "groceryoptima-alb-${var.environment}-"
  vpc_id      = aws_vpc.main.id

  ingress {
    description = "HTTP"
    from_port   = 80
    to_port     = 80
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  ingress {
    description = "HTTPS"
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = {
    Name = "groceryoptima-alb-sg-${var.environment}"
  }

  lifecycle {
    create_before_destroy = true
  }
}

# Security Group for Frontend Application
resource "aws_security_group" "frontend" {
  name_prefix = "groceryoptima-frontend-${var.environment}-"
  vpc_id      = aws_vpc.main.id

  ingress {
    description     = "HTTP from ALB"
    from_port       = 80
    to_port         = 80
    protocol        = "tcp"
    security_groups = [aws_security_group.alb.id]
  }

  ingress {
    description     = "HTTPS from ALB"
    from_port       = 443
    to_port         = 443
    protocol        = "tcp"
    security_groups = [aws_security_group.alb.id]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = {
    Name = "groceryoptima-frontend-sg-${var.environment}"
  }

  lifecycle {
    create_before_destroy = true
  }
}

# Security Group for Backend/API Services
resource "aws_security_group" "backend" {
  name_prefix = "groceryoptima-backend-${var.environment}-"
  vpc_id      = aws_vpc.main.id

  ingress {
    description     = "HTTP from Frontend"
    from_port       = 80
    to_port         = 80
    protocol        = "tcp"
    security_groups = [aws_security_group.frontend.id]
  }

  ingress {
    description     = "HTTPS from Frontend"
    from_port       = 443
    to_port         = 443
    protocol        = "tcp"
    security_groups = [aws_security_group.frontend.id]
  }

  ingress {
    description = "WebSocket from Frontend"
    from_port   = 8080
    to_port     = 8080
    protocol    = "tcp"
    security_groups = [aws_security_group.frontend.id]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = {
    Name = "groceryoptima-backend-sg-${var.environment}"
  }

  lifecycle {
    create_before_destroy = true
  }
}

# Security Group for RDS PostgreSQL
resource "aws_security_group" "rds" {
  name_prefix = "groceryoptima-rds-${var.environment}-"
  vpc_id      = aws_vpc.main.id

  ingress {
    description     = "PostgreSQL from Backend"
    from_port       = 5432
    to_port         = 5432
    protocol        = "tcp"
    security_groups = [aws_security_group.backend.id]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = {
    Name = "groceryoptima-rds-sg-${var.environment}"
  }

  lifecycle {
    create_before_destroy = true
  }
}

# Security Group for ElastiCache Redis
resource "aws_security_group" "redis" {
  name_prefix = "groceryoptima-redis-${var.environment}-"
  vpc_id      = aws_vpc.main.id

  ingress {
    description     = "Redis from Backend"
    from_port       = 6379
    to_port         = 6379
    protocol        = "tcp"
    security_groups = [aws_security_group.backend.id]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = {
    Name = "groceryoptima-redis-sg-${var.environment}"
  }

  lifecycle {
    create_before_destroy = true
  }
}

# Security Group for OpenSearch
resource "aws_security_group" "opensearch" {
  name_prefix = "groceryoptima-opensearch-${var.environment}-"
  vpc_id      = aws_vpc.main.id

  ingress {
    description     = "OpenSearch HTTPS from Backend"
    from_port       = 443
    to_port         = 443
    protocol        = "tcp"
    security_groups = [aws_security_group.backend.id]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = {
    Name = "groceryoptima-opensearch-sg-${var.environment}"
  }

  lifecycle {
    create_before_destroy = true
  }
}

# Security Group for EKS Cluster
resource "aws_security_group" "eks_cluster" {
  name_prefix = "groceryoptima-eks-cluster-${var.environment}-"
  vpc_id      = aws_vpc.main.id

  ingress {
    description = "Allow all traffic from within VPC"
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = [var.vpc_cidr]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = {
    Name = "groceryoptima-eks-cluster-sg-${var.environment}"
  }

  lifecycle {
    create_before_destroy = true
  }
}

# Security Group for EKS Nodes
resource "aws_security_group" "eks_nodes" {
  name_prefix = "groceryoptima-eks-nodes-${var.environment}-"
  vpc_id      = aws_vpc.main.id

  ingress {
    description = "Allow all traffic from within VPC"
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = [var.vpc_cidr]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = {
    Name = "groceryoptima-eks-nodes-sg-${var.environment}"
  }

  lifecycle {
    create_before_destroy = true
  }
}

# ========================================
# VPC ENDPOINTS (for AWS services)
# ========================================

# VPC Endpoint for S3
resource "aws_vpc_endpoint" "s3" {
  vpc_id       = aws_vpc.main.id
  service_name = "com.amazonaws.${var.aws_region}.s3"

  tags = {
    Name = "groceryoptima-s3-endpoint-${var.environment}"
  }
}

# VPC Endpoint for DynamoDB (for Terraform state locking)
resource "aws_vpc_endpoint" "dynamodb" {
  count        = var.create_terraform_state_bucket ? 1 : 0
  vpc_id       = aws_vpc.main.id
  service_name = "com.amazonaws.${var.aws_region}.dynamodb"

  tags = {
    Name = "groceryoptima-dynamodb-endpoint-${var.environment}"
  }
}

# VPC Endpoint for CloudWatch Logs
resource "aws_vpc_endpoint" "logs" {
  count             = var.enable_vpc_endpoints ? 1 : 0
  vpc_id            = aws_vpc.main.id
  service_name      = "com.amazonaws.${var.aws_region}.logs"
  vpc_endpoint_type = "Interface"

  security_group_ids = [aws_security_group.backend.id]
  subnet_ids         = aws_subnet.private[*].id

  private_dns_enabled = true

  tags = {
    Name = "groceryoptima-logs-endpoint-${var.environment}"
  }
}

# VPC Endpoint for ECR (for container images)
resource "aws_vpc_endpoint" "ecr_dkr" {
  count             = var.enable_vpc_endpoints ? 1 : 0
  vpc_id            = aws_vpc.main.id
  service_name      = "com.amazonaws.${var.aws_region}.ecr.dkr"
  vpc_endpoint_type = "Interface"

  security_group_ids = [aws_security_group.backend.id]
  subnet_ids         = aws_subnet.private[*].id

  private_dns_enabled = true

  tags = {
    Name = "groceryoptima-ecr-dkr-endpoint-${var.environment}"
  }
}

# VPC Endpoint for ECR API
resource "aws_vpc_endpoint" "ecr_api" {
  count             = var.enable_vpc_endpoints ? 1 : 0
  vpc_id            = aws_vpc.main.id
  service_name      = "com.amazonaws.${var.aws_region}.ecr.api"
  vpc_endpoint_type = "Interface"

  security_group_ids = [aws_security_group.backend.id]
  subnet_ids         = aws_subnet.private[*].id

  private_dns_enabled = true

  tags = {
    Name = "groceryoptima-ecr-api-endpoint-${var.environment}"
  }
}

# ========================================
# DATABASE - RDS POSTGRESQL
# ========================================

# DB Subnet Group for RDS
resource "aws_db_subnet_group" "main" {
  count       = var.create_database_subnet_group ? 1 : 0
  name        = var.database_subnet_group_name
  description = "Subnet group for GroceryOptima RDS PostgreSQL database"
  subnet_ids  = aws_subnet.database[*].id

  tags = {
    Name = "groceryoptima-db-subnet-group-${var.environment}"
  }
}

# RDS Parameter Group
resource "aws_db_parameter_group" "main" {
  family = "postgres15"
  name   = "groceryoptima-postgres15-${var.environment}"

  parameter {
    name  = "log_statement"
    value = "all"
  }

  parameter {
    name  = "log_min_duration_statement"
    value = "1000"
  }

  parameter {
    name  = "shared_preload_libraries"
    value = "pg_stat_statements"
  }

  parameter {
    name  = "pg_stat_statements.track"
    value = "all"
  }

  parameter {
    name  = "pg_stat_statements.max"
    value = "10000"
  }

  parameter {
    name  = "max_connections"
    value = "100"
  }

  parameter {
    name  = "work_mem"
    value = "4096"
  }

  tags = {
    Name = "groceryoptima-postgres15-params-${var.environment}"
  }
}

# RDS Option Group
resource "aws_db_option_group" "main" {
  engine_name          = "postgres"
  major_engine_version = "15"
  name                 = "groceryoptima-postgres15-options-${var.environment}"

  option {
    option_name = "pg_stat_statements"
    option_settings {
      name  = "track_activity_query_size"
      value = "2048"
    }
  }

  tags = {
    Name = "groceryoptima-postgres15-options-${var.environment}"
  }
}

# KMS Key for RDS Encryption
resource "aws_kms_key" "rds" {
  count                   = var.enable_encryption ? 1 : 0
  description             = "KMS key for RDS PostgreSQL encryption"
  deletion_window_in_days = 30

  tags = {
    Name = "groceryoptima-rds-key-${var.environment}"
  }
}

resource "aws_kms_alias" "rds" {
  count         = var.enable_encryption ? 1 : 0
  name          = "alias/groceryoptima-rds-${var.environment}"
  target_key_id = aws_kms_key.rds[0].key_id
}

# RDS PostgreSQL Database
resource "aws_db_instance" "main" {
  identifier = "groceryoptima-postgres-${var.environment}"

  # Engine Configuration
  engine         = "postgres"
  engine_version = "15.4"
  instance_class = var.db_instance_class

  # Database Configuration
  db_name  = "groceryoptima"
  username = "groceryoptima_admin"
  password = random_password.db_password.result
  port     = 5432

  # Storage Configuration
  allocated_storage     = var.db_allocated_storage
  max_allocated_storage = var.db_max_allocated_storage
  storage_type          = "gp3"
  storage_encrypted     = var.enable_encryption
  kms_key_id           = var.enable_encryption ? aws_kms_key.rds[0].arn : null

  # Network Configuration
  db_subnet_group_name   = var.create_database_subnet_group ? aws_db_subnet_group.main[0].name : null
  vpc_security_group_ids = [aws_security_group.rds.id]
  publicly_accessible    = false

  # Parameter & Option Groups
  parameter_group_name = aws_db_parameter_group.main.name
  option_group_name    = aws_db_option_group.main.name

  # Maintenance & Backup
  maintenance_window              = "sun:03:00-sun:04:00"
  backup_window                  = "02:00-03:00"
  backup_retention_period        = var.backup_retention_days
  copy_tags_to_snapshot         = true
  delete_automated_backups      = true
  deletion_protection           = var.environment == "prod"
  skip_final_snapshot           = var.environment != "prod"
  final_snapshot_identifier     = var.environment == "prod" ? "groceryoptima-final-snapshot-${formatdate("YYYY-MM-DD-hhmm", timestamp())}" : null

  # Performance & Monitoring
  performance_insights_enabled    = var.enable_detailed_monitoring
  performance_insights_kms_key_id = var.enable_encryption ? aws_kms_key.rds[0].arn : null
  monitoring_interval            = var.enable_detailed_monitoring ? 60 : 0
  monitoring_role_arn           = var.enable_detailed_monitoring ? aws_iam_role.rds_enhanced_monitoring[0].arn : null

  # Auto Minor Version Update
  auto_minor_version_upgrade = true

  # Apply Immediately (for development)
  apply_immediately = var.environment != "prod"

  tags = {
    Name        = "groceryoptima-postgres-${var.environment}"
    Environment = var.environment
    Service     = "database"
    Engine      = "postgres"
  }

  depends_on = [
    aws_db_subnet_group.main,
    aws_db_parameter_group.main,
    aws_db_option_group.main
  ]

  lifecycle {
    prevent_destroy = false # Set to true in production
  }
}

# Random Password for Database
resource "random_password" "db_password" {
  length           = 32
  special          = true
  override_special = "!#$%&*()-_=+[]{}<>:?"
}

# IAM Role for RDS Enhanced Monitoring
resource "aws_iam_role" "rds_enhanced_monitoring" {
  count = var.enable_detailed_monitoring ? 1 : 0
  name  = "groceryoptima-rds-enhanced-monitoring-${var.environment}"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Action = "sts:AssumeRole"
        Effect = "Allow"
        Principal = {
          Service = "monitoring.rds.amazonaws.com"
        }
      }
    ]
  })

  tags = {
    Name = "groceryoptima-rds-monitoring-role-${var.environment}"
  }
}

# Attach RDS Enhanced Monitoring Policy
resource "aws_iam_role_policy_attachment" "rds_enhanced_monitoring" {
  count      = var.enable_detailed_monitoring ? 1 : 0
  role       = aws_iam_role.rds_enhanced_monitoring[0].name
  policy_arn = "arn:aws:iam::aws:policy/service-role/AmazonRDSEnhancedMonitoringRole"
}

# CloudWatch Alarms for RDS
resource "aws_cloudwatch_metric_alarm" "rds_cpu" {
  count               = var.enable_detailed_monitoring ? 1 : 0
  alarm_name          = "groceryoptima-rds-cpu-${var.environment}"
  comparison_operator = "GreaterThanThreshold"
  evaluation_periods  = "2"
  metric_name         = "CPUUtilization"
  namespace           = "AWS/RDS"
  period              = "300"
  statistic           = "Average"
  threshold           = "80"
  alarm_description   = "RDS CPU utilization is too high"
  alarm_actions       = var.enable_detailed_monitoring ? [aws_sns_topic.rds_alerts[0].arn] : []

  dimensions = {
    DBInstanceIdentifier = aws_db_instance.main.identifier
  }

  tags = {
    Name = "groceryoptima-rds-cpu-alarm-${var.environment}"
  }
}

resource "aws_cloudwatch_metric_alarm" "rds_free_storage" {
  count               = var.enable_detailed_monitoring ? 1 : 0
  alarm_name          = "groceryoptima-rds-storage-${var.environment}"
  comparison_operator = "LessThanThreshold"
  evaluation_periods  = "1"
  metric_name         = "FreeStorageSpace"
  namespace           = "AWS/RDS"
  period              = "300"
  statistic           = "Average"
  threshold           = "2000000000" # 2GB in bytes
  alarm_description   = "RDS free storage space is low"
  alarm_actions       = var.enable_detailed_monitoring ? [aws_sns_topic.rds_alerts[0].arn] : []

  dimensions = {
    DBInstanceIdentifier = aws_db_instance.main.identifier
  }

  tags = {
    Name = "groceryoptima-rds-storage-alarm-${var.environment}"
  }
}

resource "aws_cloudwatch_metric_alarm" "rds_database_connections" {
  count               = var.enable_detailed_monitoring ? 1 : 0
  alarm_name          = "groceryoptima-rds-connections-${var.environment}"
  comparison_operator = "GreaterThanThreshold"
  evaluation_periods  = "2"
  metric_name         = "DatabaseConnections"
  namespace           = "AWS/RDS"
  period              = "300"
  statistic           = "Average"
  threshold           = "80"
  alarm_description   = "RDS database connections are too high"
  alarm_actions       = var.enable_detailed_monitoring ? [aws_sns_topic.rds_alerts[0].arn] : []

  dimensions = {
    DBInstanceIdentifier = aws_db_instance.main.identifier
  }

  tags = {
    Name = "groceryoptima-rds-connections-alarm-${var.environment}"
  }
}

# SNS Topic for RDS Alerts
resource "aws_sns_topic" "rds_alerts" {
  count = var.enable_detailed_monitoring ? 1 : 0
  name  = "groceryoptima-rds-alerts-${var.environment}"

  tags = {
    Name = "groceryoptima-rds-alerts-${var.environment}"
  }
}

# SNS Topic Subscription (Email)
resource "aws_sns_topic_subscription" "rds_alerts_email" {
  count     = var.enable_detailed_monitoring && var.alarm_email != "" ? 1 : 0
  topic_arn = aws_sns_topic.rds_alerts[0].arn
  protocol  = "email"
  endpoint  = var.alarm_email
}

# ========================================
# CACHE - ELASTICACHE REDIS
# ========================================

# ElastiCache Subnet Group
resource "aws_elasticache_subnet_group" "main" {
  count       = var.create_elasticache_subnet_group ? 1 : 0
  name        = var.elasticache_subnet_group_name
  description = "Subnet group for GroceryOptima ElastiCache Redis cluster"
  subnet_ids  = aws_subnet.elasticache[*].id

  tags = {
    Name = "groceryoptima-elasticache-subnet-group-${var.environment}"
  }
}

# ElastiCache Parameter Group
resource "aws_elasticache_parameter_group" "main" {
  family = "redis7"
  name   = "groceryoptima-redis7-${var.environment}"

  parameter {
    name  = "maxmemory-policy"
    value = "volatile-lru"
  }

  parameter {
    name  = "maxmemory-samples"
    value = "10"
  }

  parameter {
    name  = "tcp-keepalive"
    value = "300"
  }

  parameter {
    name  = "maxclients"
    value = "65000"
  }

  parameter {
    name  = "timeout"
    value = "300"
  }

  parameter {
    name  = "appendonly"
    value = "yes"
  }

  parameter {
    name  = "appendfsync"
    value = "everysec"
  }

  tags = {
    Name = "groceryoptima-redis7-params-${var.environment}"
  }
}

# ElastiCache Redis Cluster
resource "aws_elasticache_cluster" "main" {
  cluster_id           = "groceryoptima-redis-${var.environment}"
  engine               = "redis"
  engine_version       = var.redis_engine_version
  node_type            = var.redis_node_type
  num_cache_nodes      = var.redis_num_cache_nodes
  port                 = 6379
  parameter_group_name = aws_elasticache_parameter_group.main.name

  # Network Configuration
  subnet_group_name  = var.create_elasticache_subnet_group ? aws_elasticache_subnet_group.main[0].name : null
  security_group_ids = [aws_security_group.redis.id]

  # Security Configuration
  at_rest_encryption_enabled = var.enable_encryption
  transit_encryption_enabled = var.redis_transit_encryption_enabled

  # KMS Configuration (only for Redis 3.2.6+)
  kms_key_id = var.enable_encryption ? aws_kms_key.redis[0].arn : null

  # Maintenance & Backup
  maintenance_window         = "sun:05:00-sun:06:00"
  snapshot_window           = "03:00-04:00"
  snapshot_retention_limit  = var.redis_snapshot_retention_limit
  final_snapshot_identifier = var.environment == "prod" ? "groceryoptima-redis-final-${formatdate("YYYY-MM-DD-hhmm", timestamp())}" : null

  # Auto Minor Version Update
  auto_minor_version_upgrade = true

  # Apply Immediately (for development)
  apply_immediately = var.environment != "prod"

  tags = {
    Name        = "groceryoptima-redis-${var.environment}"
    Environment = var.environment
    Service     = "cache"
    Engine      = "redis"
  }

  depends_on = [
    aws_elasticache_subnet_group.main,
    aws_elasticache_parameter_group.main
  ]
}

# KMS Key for Redis Encryption
resource "aws_kms_key" "redis" {
  count                   = var.enable_encryption ? 1 : 0
  description             = "KMS key for ElastiCache Redis encryption"
  deletion_window_in_days = 30

  tags = {
    Name = "groceryoptima-redis-key-${var.environment}"
  }
}

resource "aws_kms_alias" "redis" {
  count         = var.enable_encryption ? 1 : 0
  name          = "alias/groceryoptima-redis-${var.environment}"
  target_key_id = aws_kms_key.redis[0].key_id
}

# CloudWatch Alarms for Redis
resource "aws_cloudwatch_metric_alarm" "redis_cpu" {
  count               = var.enable_detailed_monitoring ? 1 : 0
  alarm_name          = "groceryoptima-redis-cpu-${var.environment}"
  comparison_operator = "GreaterThanThreshold"
  evaluation_periods  = "2"
  metric_name         = "CPUUtilization"
  namespace           = "AWS/ElastiCache"
  period              = "300"
  statistic           = "Average"
  threshold           = "80"
  alarm_description   = "Redis CPU utilization is too high"
  alarm_actions       = var.enable_detailed_monitoring ? [aws_sns_topic.redis_alerts[0].arn] : []

  dimensions = {
    CacheClusterId = aws_elasticache_cluster.main.cluster_id
  }

  tags = {
    Name = "groceryoptima-redis-cpu-alarm-${var.environment}"
  }
}

resource "aws_cloudwatch_metric_alarm" "redis_memory" {
  count               = var.enable_detailed_monitoring ? 1 : 0
  alarm_name          = "groceryoptima-redis-memory-${var.environment}"
  comparison_operator = "GreaterThanThreshold"
  evaluation_periods  = "2"
  metric_name         = "DatabaseMemoryUsagePercentage"
  namespace           = "AWS/ElastiCache"
  period              = "300"
  statistic           = "Average"
  threshold           = "80"
  alarm_description   = "Redis memory usage is too high"
  alarm_actions       = var.enable_detailed_monitoring ? [aws_sns_topic.redis_alerts[0].arn] : []

  dimensions = {
    CacheClusterId = aws_elasticache_cluster.main.cluster_id
  }

  tags = {
    Name = "groceryoptima-redis-memory-alarm-${var.environment}"
  }
}

resource "aws_cloudwatch_metric_alarm" "redis_connections" {
  count               = var.enable_detailed_monitoring ? 1 : 0
  alarm_name          = "groceryoptima-redis-connections-${var.environment}"
  comparison_operator = "GreaterThanThreshold"
  evaluation_periods  = "2"
  metric_name         = "CurrConnections"
  namespace           = "AWS/ElastiCache"
  period              = "300"
  statistic           = "Average"
  threshold           = "50000"
  alarm_description   = "Redis connection count is too high"
  alarm_actions       = var.enable_detailed_monitoring ? [aws_sns_topic.redis_alerts[0].arn] : []

  dimensions = {
    CacheClusterId = aws_elasticache_cluster.main.cluster_id
  }

  tags = {
    Name = "groceryoptima-redis-connections-alarm-${var.environment}"
  }
}

# SNS Topic for Redis Alerts
resource "aws_sns_topic" "redis_alerts" {
  count = var.enable_detailed_monitoring ? 1 : 0
  name  = "groceryoptima-redis-alerts-${var.environment}"

  tags = {
    Name = "groceryoptima-redis-alerts-${var.environment}"
  }
}

# SNS Topic Subscription (Email)
resource "aws_sns_topic_subscription" "redis_alerts_email" {
  count     = var.enable_detailed_monitoring && var.alarm_email != "" ? 1 : 0
  topic_arn = aws_sns_topic.redis_alerts[0].arn
  protocol  = "email"
  endpoint  = var.alarm_email
}

# ========================================
# SEARCH - OPENSEARCH DOMAIN
# ========================================

# OpenSearch Domain
resource "aws_opensearch_domain" "main" {
  domain_name    = "groceryoptima-${var.environment}"
  engine_version = var.opensearch_engine_version

  # Cluster Configuration
  cluster_config {
    instance_type            = var.opensearch_instance_type
    instance_count          = var.opensearch_instance_count
    dedicated_master_enabled = var.opensearch_dedicated_master_enabled
    master_instance_type    = var.opensearch_dedicated_master_enabled ? var.opensearch_master_instance_type : null
    master_instance_count   = var.opensearch_dedicated_master_enabled ? var.opensearch_master_instance_count : null
    zone_awareness_enabled  = var.opensearch_instance_count > 1

    dynamic "zone_awareness_config" {
      for_each = var.opensearch_instance_count > 1 ? [1] : []
      content {
        availability_zone_count = var.opensearch_availability_zone_count
      }
    }
  }

  # EBS Configuration
  ebs_options {
    ebs_enabled = true
    volume_size = var.opensearch_ebs_volume_size
    volume_type = var.opensearch_volume_type
    iops        = var.opensearch_volume_type == "io1" ? var.opensearch_iops : null
  }

  # Network Configuration
  vpc_options {
    subnet_ids         = slice(aws_subnet.private[*].id, 0, var.opensearch_instance_count)
    security_group_ids = [aws_security_group.opensearch.id]
  }

  # Security Configuration
  encrypt_at_rest {
    enabled    = var.enable_encryption
    kms_key_id = var.enable_encryption ? aws_kms_key.opensearch[0].arn : null
  }

  domain_endpoint_options {
    enforce_https       = true
    tls_security_policy = "Policy-Min-TLS-1-2-2019-07"
  }

  node_to_node_encryption {
    enabled = var.enable_encryption
  }

  # Access Policies
  access_policies = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Principal = {
          AWS = "*"
        }
        Action = "es:*"
        Resource = "arn:aws:es:${var.aws_region}:${data.aws_caller_identity.current.account_id}:domain/groceryoptima-${var.environment}/*"
        Condition = {
          IpAddress = {
            "aws:SourceIp" = var.opensearch_allowed_cidr_blocks
          }
        }
      }
    ]
  })

  # Advanced Security Options
  advanced_security_options {
    enabled                        = var.opensearch_advanced_security_enabled
    internal_user_database_enabled = var.opensearch_internal_user_database_enabled
    master_user_options {
      master_user_arn = var.opensearch_master_user_arn != "" ? var.opensearch_master_user_arn : null
    }
  }

  # Auto-Tune
  auto_tune_options {
    desired_state       = var.opensearch_auto_tune_enabled ? "ENABLED" : "DISABLED"
    rollback_on_disable = "NO_ROLLBACK"
  }

  # Log Publishing
  log_publishing_options {
    cloudwatch_log_group_arn = var.enable_detailed_monitoring ? aws_cloudwatch_log_group.opensearch[0].arn : null
    log_type                 = "INDEX_SLOW_LOGS"
    enabled                  = var.enable_detailed_monitoring
  }

  log_publishing_options {
    cloudwatch_log_group_arn = var.enable_detailed_monitoring ? aws_cloudwatch_log_group.opensearch[0].arn : null
    log_type                 = "SEARCH_SLOW_LOGS"
    enabled                  = var.enable_detailed_monitoring
  }

  log_publishing_options {
    cloudwatch_log_group_arn = var.enable_detailed_monitoring ? aws_cloudwatch_log_group.opensearch[0].arn : null
    log_type                 = "ES_APPLICATION_LOGS"
    enabled                  = var.enable_detailed_monitoring
  }

  # Tags
  tags = {
    Name        = "groceryoptima-opensearch-${var.environment}"
    Environment = var.environment
    Service     = "search"
    Engine      = "opensearch"
  }

  depends_on = [
    aws_vpc.main,
    aws_subnet.private,
    aws_security_group.opensearch
  ]
}

# KMS Key for OpenSearch Encryption
resource "aws_kms_key" "opensearch" {
  count                   = var.enable_encryption ? 1 : 0
  description             = "KMS key for OpenSearch encryption"
  deletion_window_in_days = 30

  tags = {
    Name = "groceryoptima-opensearch-key-${var.environment}"
  }
}

resource "aws_kms_alias" "opensearch" {
  count         = var.enable_encryption ? 1 : 0
  name          = "alias/groceryoptima-opensearch-${var.environment}"
  target_key_id = aws_kms_key.opensearch[0].key_id
}

# CloudWatch Log Group for OpenSearch
resource "aws_cloudwatch_log_group" "opensearch" {
  count             = var.enable_detailed_monitoring ? 1 : 0
  name              = "/aws/opensearch/groceryoptima-${var.environment}"
  retention_in_days = var.opensearch_log_retention_days

  tags = {
    Name = "groceryoptima-opensearch-logs-${var.environment}"
  }
}

# CloudWatch Alarms for OpenSearch
resource "aws_cloudwatch_metric_alarm" "opensearch_cpu" {
  count               = var.enable_detailed_monitoring ? 1 : 0
  alarm_name          = "groceryoptima-opensearch-cpu-${var.environment}"
  comparison_operator = "GreaterThanThreshold"
  evaluation_periods  = "2"
  metric_name         = "CPUUtilization"
  namespace           = "AWS/ES"
  period              = "300"
  statistic           = "Average"
  threshold           = "80"
  alarm_description   = "OpenSearch CPU utilization is too high"
  alarm_actions       = var.enable_detailed_monitoring ? [aws_sns_topic.opensearch_alerts[0].arn] : []

  dimensions = {
    DomainName = aws_opensearch_domain.main.domain_name
    ClientId   = data.aws_caller_identity.current.account_id
  }

  tags = {
    Name = "groceryoptima-opensearch-cpu-alarm-${var.environment}"
  }
}

resource "aws_cloudwatch_metric_alarm" "opensearch_free_storage" {
  count               = var.enable_detailed_monitoring ? 1 : 0
  alarm_name          = "groceryoptima-opensearch-storage-${var.environment}"
  comparison_operator = "LessThanThreshold"
  evaluation_periods  = "1"
  metric_name         = "FreeStorageSpace"
  namespace           = "AWS/ES"
  period              = "300"
  statistic           = "Average"
  threshold           = "2000000000" # 2GB in bytes
  alarm_description   = "OpenSearch free storage space is low"
  alarm_actions       = var.enable_detailed_monitoring ? [aws_sns_topic.opensearch_alerts[0].arn] : []

  dimensions = {
    DomainName = aws_opensearch_domain.main.domain_name
    ClientId   = data.aws_caller_identity.current.account_id
  }

  tags = {
    Name = "groceryoptima-opensearch-storage-alarm-${var.environment}"
  }
}

resource "aws_cloudwatch_metric_alarm" "opensearch_cluster_status_red" {
  count               = var.enable_detailed_monitoring ? 1 : 0
  alarm_name          = "groceryoptima-opensearch-red-status-${var.environment}"
  comparison_operator = "GreaterThanThreshold"
  evaluation_periods  = "1"
  metric_name         = "ClusterStatus.red"
  namespace           = "AWS/ES"
  period              = "300"
  statistic           = "Maximum"
  threshold           = "0"
  alarm_description   = "OpenSearch cluster status is red (critical)"
  alarm_actions       = var.enable_detailed_monitoring ? [aws_sns_topic.opensearch_alerts[0].arn] : []

  dimensions = {
    DomainName = aws_opensearch_domain.main.domain_name
    ClientId   = data.aws_caller_identity.current.account_id
  }

  tags = {
    Name = "groceryoptima-opensearch-red-status-alarm-${var.environment}"
  }
}

# SNS Topic for OpenSearch Alerts
resource "aws_sns_topic" "opensearch_alerts" {
  count = var.enable_detailed_monitoring ? 1 : 0
  name  = "groceryoptima-opensearch-alerts-${var.environment}"

  tags = {
    Name = "groceryoptima-opensearch-alerts-${var.environment}"
  }
}

# SNS Topic Subscription (Email)
resource "aws_sns_topic_subscription" "opensearch_alerts_email" {
  count     = var.enable_detailed_monitoring && var.alarm_email != "" ? 1 : 0
  topic_arn = aws_sns_topic.opensearch_alerts[0].arn
  protocol  = "email"
  endpoint  = var.alarm_email
}

# ========================================
# API GATEWAY - REST & WEBSOCKET
# ========================================

# Application Load Balancer (placeholder for VPC Link target)
resource "aws_lb" "main" {
  count              = var.create_application_load_balancer ? 1 : 0
  name               = var.alb_name
  internal           = false
  load_balancer_type = "application"
  security_groups    = [aws_security_group.alb.id]
  subnets            = aws_subnet.public[*].id

  enable_deletion_protection = var.alb_enable_deletion_protection

  tags = {
    Name = "groceryoptima-alb-${var.environment}"
  }
}

# Cognito User Pool (placeholder for authorizer)
resource "aws_cognito_user_pool" "main" {
  count = var.create_cognito_authorizer ? 1 : 0
  name  = "groceryoptima-users-${var.environment}"

  password_policy {
    minimum_length    = 8
    require_lowercase = true
    require_numbers   = true
    require_symbols   = false
    require_uppercase = true
  }

  auto_verified_attributes = ["email"]

  tags = {
    Name = "groceryoptima-cognito-${var.environment}"
  }
}

# ACM Certificate for custom domain (placeholder)
resource "aws_acm_certificate" "api" {
  count             = var.create_custom_domain ? 1 : 0
  domain_name       = var.api_domain_name
  validation_method = "DNS"

  tags = {
    Name = "groceryoptima-api-cert-${var.environment}"
  }
}

resource "aws_acm_certificate" "websocket" {
  count             = var.create_custom_domain ? 1 : 0
  domain_name       = var.websocket_domain_name
  validation_method = "DNS"

  tags = {
    Name = "groceryoptima-websocket-cert-${var.environment}"
  }
}

# API Gateway VPC Link for private integration
resource "aws_api_gateway_vpc_link" "main" {
  count       = var.create_vpc_link && var.create_application_load_balancer ? 1 : 0
  name        = "groceryoptima-vpc-link-${var.environment}"
  description = "VPC Link for API Gateway to access private resources"

  target_arns = aws_lb.main[*].arn

  tags = {
    Name = "groceryoptima-vpc-link-${var.environment}"
  }
}

# API Gateway REST API
resource "aws_api_gateway_rest_api" "main" {
  count       = var.create_api_gateway ? 1 : 0
  name        = "groceryoptima-api-${var.environment}"
  description = "GroceryOptima REST API Gateway"

  endpoint_configuration {
    types = ["REGIONAL"]
  }

  binary_media_types = ["application/json", "application/xml", "multipart/form-data"]

  tags = {
    Name = "groceryoptima-api-${var.environment}"
  }
}

# API Gateway WebSocket API
resource "aws_apigatewayv2_api" "websocket" {
  count         = var.create_websocket_api ? 1 : 0
  name          = "groceryoptima-websocket-${var.environment}"
  description   = "GroceryOptima WebSocket API for real-time agent communication"
  protocol_type = "WEBSOCKET"

  route_selection_expression = "$request.body.action"

  tags = {
    Name = "groceryoptima-websocket-${var.environment}"
  }
}

# API Gateway Authorizer for REST API
resource "aws_api_gateway_authorizer" "cognito" {
  count          = var.create_api_gateway && var.create_cognito_authorizer ? 1 : 0
  name           = "groceryoptima-cognito-authorizer-${var.environment}"
  rest_api_id    = aws_api_gateway_rest_api.main[0].id
  type           = "COGNITO_USER_POOLS"
  provider_arns  = [aws_cognito_user_pool.main[0].arn]
  identity_source = "method.request.header.Authorization"
}

# API Gateway Authorizer for WebSocket API
resource "aws_apigatewayv2_authorizer" "cognito" {
  count                            = var.create_websocket_api && var.create_cognito_authorizer ? 1 : 0
  api_id                           = aws_apigatewayv2_api.websocket[0].id
  authorizer_type                  = "AWS_IAM"
  name                             = "groceryoptima-websocket-authorizer-${var.environment}"
  identity_source                  = ["$request.header.Authorization"]
  authorizer_credentials_arn       = aws_iam_role.api_gateway_authorizer[0].arn
}

# IAM Role for API Gateway Authorizer
resource "aws_iam_role" "api_gateway_authorizer" {
  count = var.create_websocket_api && var.create_cognito_authorizer ? 1 : 0
  name  = "groceryoptima-api-gateway-authorizer-${var.environment}"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Action = "sts:AssumeRole"
        Effect = "Allow"
        Principal = {
          Service = "apigateway.amazonaws.com"
        }
      }
    ]
  })

  tags = {
    Name = "groceryoptima-api-gateway-authorizer-${var.environment}"
  }
}

# API Gateway Resource Policy
resource "aws_api_gateway_rest_api_policy" "main" {
  count       = var.create_api_gateway ? 1 : 0
  rest_api_id = aws_api_gateway_rest_api.main[0].id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Principal = "*"
        Action = "execute-api:Invoke"
        Resource = "arn:aws:execute-api:${var.aws_region}:${data.aws_caller_identity.current.account_id}:${aws_api_gateway_rest_api.main[0].id}/*"
        Condition = {
          IpAddress = {
            "aws:SourceIp" = var.api_allowed_cidr_blocks
          }
        }
      }
    ]
  })
}

# WebSocket API Resource Policy
resource "aws_apigatewayv2_api_policy" "websocket" {
  count    = var.create_websocket_api ? 1 : 0
  api_id   = aws_apigatewayv2_api.websocket[0].id
  policy   = aws_api_gateway_rest_api_policy.main[0].policy
}

# API Gateway Stages
resource "aws_api_gateway_deployment" "main" {
  count       = var.create_api_gateway ? 1 : 0
  rest_api_id = aws_api_gateway_rest_api.main[0].id
  stage_name  = var.environment

  depends_on = [
    aws_api_gateway_integration.main,
    aws_api_gateway_integration_response.main,
    aws_api_gateway_method_response.main
  ]

  lifecycle {
    create_before_destroy = true
  }
}

resource "aws_apigatewayv2_deployment" "websocket" {
  count    = var.create_websocket_api ? 1 : 0
  api_id   = aws_apigatewayv2_api.websocket[0].id

  depends_on = [
    aws_apigatewayv2_integration.websocket_connect,
    aws_apigatewayv2_integration.websocket_disconnect,
    aws_apigatewayv2_integration.websocket_default
  ]

  lifecycle {
    create_before_destroy = true
  }
}

resource "aws_apigatewayv2_stage" "websocket" {
  count        = var.create_websocket_api ? 1 : 0
  api_id       = aws_apigatewayv2_api.websocket[0].id
  deployment_id = aws_apigatewayv2_deployment.websocket[0].id
  name         = var.environment

  access_log_settings {
    destination_arn = aws_cloudwatch_log_group.api_gateway.arn
    format          = jsonencode({
      requestId               = "$context.requestId"
      ip                      = "$context.identity.sourceIp"
      requestTime             = "$context.requestTime"
      httpMethod              = "$context.httpMethod"
      routeKey                = "$context.routeKey"
      status                  = "$context.status"
      protocol                = "$context.protocol"
      responseLength          = "$context.responseLength"
      integrationErrorMessage = "$context.integrationErrorMessage"
      errorMessage            = "$context.error.message"
      errorType               = "$context.error.responseType"
    })
  }

  tags = {
    Name = "groceryoptima-websocket-stage-${var.environment}"
  }
}

# API Gateway Resources and Methods
resource "aws_api_gateway_resource" "shopping" {
  count       = var.create_api_gateway ? 1 : 0
  rest_api_id = aws_api_gateway_rest_api.main[0].id
  parent_id   = aws_api_gateway_rest_api.main[0].root_resource_id
  path_part   = "shopping"
}

resource "aws_api_gateway_resource" "lists" {
  count       = var.create_api_gateway ? 1 : 0
  rest_api_id = aws_api_gateway_rest_api.main[0].id
  parent_id   = aws_api_gateway_resource.shopping[0].id
  path_part   = "lists"
}

resource "aws_api_gateway_resource" "optimizations" {
  count       = var.create_api_gateway ? 1 : 0
  rest_api_id = aws_api_gateway_rest_api.main[0].id
  parent_id   = aws_api_gateway_resource.shopping[0].id
  path_part   = "optimizations"
}

resource "aws_api_gateway_resource" "agents" {
  count       = var.create_api_gateway ? 1 : 0
  rest_api_id = aws_api_gateway_rest_api.main[0].id
  parent_id   = aws_api_gateway_rest_api.main[0].root_resource_id
  path_part   = "agents"
}

# API Gateway Methods
resource "aws_api_gateway_method" "lists_get" {
  count         = var.create_api_gateway ? 1 : 0
  rest_api_id   = aws_api_gateway_rest_api.main[0].id
  resource_id   = aws_api_gateway_resource.lists[0].id
  http_method   = "GET"
  authorization = var.create_cognito_authorizer ? "COGNITO_USER_POOLS" : "NONE"
  authorizer_id = var.create_cognito_authorizer ? aws_api_gateway_authorizer.cognito[0].id : null
}

resource "aws_api_gateway_method" "lists_post" {
  count         = var.create_api_gateway ? 1 : 0
  rest_api_id   = aws_api_gateway_rest_api.main[0].id
  resource_id   = aws_api_gateway_resource.lists[0].id
  http_method   = "POST"
  authorization = var.create_cognito_authorizer ? "COGNITO_USER_POOLS" : "NONE"
  authorizer_id = var.create_cognito_authorizer ? aws_api_gateway_authorizer.cognito[0].id : null
}

resource "aws_api_gateway_method" "optimizations_post" {
  count         = var.create_api_gateway ? 1 : 0
  rest_api_id   = aws_api_gateway_rest_api.main[0].id
  resource_id   = aws_api_gateway_resource.optimizations[0].id
  http_method   = "POST"
  authorization = var.create_cognito_authorizer ? "COGNITO_USER_POOLS" : "NONE"
  authorizer_id = var.create_cognito_authorizer ? aws_api_gateway_authorizer.cognito[0].id : null
}

resource "aws_api_gateway_method" "agents_get" {
  count         = var.create_api_gateway ? 1 : 0
  rest_api_id   = aws_api_gateway_rest_api.main[0].id
  resource_id   = aws_api_gateway_resource.agents[0].id
  http_method   = "GET"
  authorization = "AWS_IAM"
}

# API Gateway Integrations
resource "aws_api_gateway_integration" "main" {
  count                   = var.create_api_gateway ? 1 : 0
  rest_api_id             = aws_api_gateway_rest_api.main[0].id
  resource_id             = aws_api_gateway_method.lists_get[0].resource_id
  http_method             = aws_api_gateway_method.lists_get[0].http_method
  integration_http_method = "POST"
  type                    = "HTTP"
  uri                     = var.api_integration_uri

  request_parameters = {
    "integration.request.header.X-Forwarded-For" = "'$context.identity.sourceIp'"
  }

  request_templates = {
    "application/json" = jsonencode({
      user_id = "$context.authorizer.claims.sub"
      method  = "$context.httpMethod"
      path    = "$context.resourcePath"
      body    = "$input.body"
    })
  }
}

resource "aws_api_gateway_integration_response" "main" {
  count       = var.create_api_gateway ? 1 : 0
  rest_api_id = aws_api_gateway_rest_api.main[0].id
  resource_id = aws_api_gateway_resource.lists[0].id
  http_method = aws_api_gateway_method.lists_get[0].http_method
  status_code = "200"

  response_parameters = {
    "method.response.header.Access-Control-Allow-Origin" = "'*'"
    "method.response.header.Access-Control-Allow-Headers" = "'Content-Type,X-Amz-Date,Authorization,X-Api-Key,X-Amz-Security-Token'"
    "method.response.header.Access-Control-Allow-Methods" = "'GET,POST,PUT,DELETE,OPTIONS'"
  }

  depends_on = [aws_api_gateway_integration.main]
}

resource "aws_api_gateway_method_response" "main" {
  count       = var.create_api_gateway ? 1 : 0
  rest_api_id = aws_api_gateway_rest_api.main[0].id
  resource_id = aws_api_gateway_resource.lists[0].id
  http_method = aws_api_gateway_method.lists_get[0].http_method
  status_code = "200"

  response_parameters = {
    "method.response.header.Access-Control-Allow-Origin" = true
    "method.response.header.Access-Control-Allow-Headers" = true
    "method.response.header.Access-Control-Allow-Methods" = true
  }
}

# WebSocket API Routes
resource "aws_apigatewayv2_route" "websocket_connect" {
  count          = var.create_websocket_api ? 1 : 0
  api_id         = aws_apigatewayv2_api.websocket[0].id
  route_key      = "$connect"
  authorization_type = var.create_cognito_authorizer ? "AWS_IAM" : "NONE"
  authorizer_id  = var.create_cognito_authorizer ? aws_apigatewayv2_authorizer.cognito[0].id : null
}

resource "aws_apigatewayv2_route" "websocket_disconnect" {
  count          = var.create_websocket_api ? 1 : 0
  api_id         = aws_apigatewayv2_api.websocket[0].id
  route_key      = "$disconnect"
}

resource "aws_apigatewayv2_route" "websocket_default" {
  count          = var.create_websocket_api ? 1 : 0
  api_id         = aws_apigatewayv2_api.websocket[0].id
  route_key      = "$default"
}

# WebSocket API Integrations
resource "aws_apigatewayv2_integration" "websocket_connect" {
  count                   = var.create_websocket_api ? 1 : 0
  api_id                  = aws_apigatewayv2_api.websocket[0].id
  integration_type        = "HTTP"
  integration_method      = "POST"
  integration_uri         = var.websocket_integration_uri
  connection_type         = "INTERNET"
  request_parameters = {
    "integration.request.header.connectionId" = "$context.connectionId"
    "integration.request.header.userId"       = "$context.authorizer.principalId"
  }
}

resource "aws_apigatewayv2_integration" "websocket_disconnect" {
  count                   = var.create_websocket_api ? 1 : 0
  api_id                  = aws_apigatewayv2_api.websocket[0].id
  integration_type        = "HTTP"
  integration_method      = "POST"
  integration_uri         = var.websocket_integration_uri
  connection_type         = "INTERNET"
  request_parameters = {
    "integration.request.header.connectionId" = "$context.connectionId"
  }
}

resource "aws_apigatewayv2_integration" "websocket_default" {
  count                   = var.create_websocket_api ? 1 : 0
  api_id                  = aws_apigatewayv2_api.websocket[0].id
  integration_type        = "HTTP"
  integration_method      = "POST"
  integration_uri         = var.websocket_integration_uri
  connection_type         = "INTERNET"
  request_parameters = {
    "integration.request.header.connectionId" = "$context.connectionId"
    "integration.request.header.message"      = "$input.body"
  }
}

# API Gateway Domain Name (optional)
resource "aws_api_gateway_domain_name" "main" {
  count                    = var.create_custom_domain ? 1 : 0
  domain_name              = var.api_domain_name
  regional_certificate_arn = aws_acm_certificate.api[0].arn

  endpoint_configuration {
    types = ["REGIONAL"]
  }

  tags = {
    Name = "groceryoptima-api-domain-${var.environment}"
  }
}

resource "aws_apigatewayv2_domain_name" "websocket" {
  count       = var.create_custom_domain ? 1 : 0
  domain_name = var.websocket_domain_name

  domain_name_configuration {
    certificate_arn = aws_acm_certificate.websocket[0].arn
    endpoint_type   = "REGIONAL"
    security_policy = "TLS_1_2"
  }

  tags = {
    Name = "groceryoptima-websocket-domain-${var.environment}"
  }
}

# CloudWatch Log Group for API Gateway
resource "aws_cloudwatch_log_group" "api_gateway" {
  count             = var.enable_detailed_monitoring ? 1 : 0
  name              = "/aws/apigateway/groceryoptima-${var.environment}"
  retention_in_days = var.api_log_retention_days

  tags = {
    Name = "groceryoptima-api-gateway-logs-${var.environment}"
  }
}

# CloudWatch Alarms for API Gateway
resource "aws_cloudwatch_metric_alarm" "api_gateway_5xx_errors" {
  count               = var.enable_detailed_monitoring ? 1 : 0
  alarm_name          = "groceryoptima-api-5xx-errors-${var.environment}"
  comparison_operator = "GreaterThanThreshold"
  evaluation_periods  = "2"
  metric_name         = "5XXError"
  namespace           = "AWS/ApiGateway"
  period              = "300"
  statistic           = "Sum"
  threshold           = "10"
  alarm_description   = "API Gateway 5XX errors are too high"
  alarm_actions       = var.enable_detailed_monitoring ? [aws_sns_topic.api_alerts[0].arn] : []

  dimensions = {
    ApiName = "groceryoptima-api-${var.environment}"
  }

  tags = {
    Name = "groceryoptima-api-5xx-alarm-${var.environment}"
  }
}

resource "aws_cloudwatch_metric_alarm" "api_gateway_latency" {
  count               = var.enable_detailed_monitoring ? 1 : 0
  alarm_name          = "groceryoptima-api-latency-${var.environment}"
  comparison_operator = "GreaterThanThreshold"
  evaluation_periods  = "2"
  metric_name         = "Latency"
  namespace           = "AWS/ApiGateway"
  period              = "300"
  statistic           = "Average"
  threshold           = "5000"
  alarm_description   = "API Gateway latency is too high"
  alarm_actions       = var.enable_detailed_monitoring ? [aws_sns_topic.api_alerts[0].arn] : []

  dimensions = {
    ApiName = "groceryoptima-api-${var.environment}"
  }

  tags = {
    Name = "groceryoptima-api-latency-alarm-${var.environment}"
  }
}

# SNS Topic for API Alerts
resource "aws_sns_topic" "api_alerts" {
  count = var.enable_detailed_monitoring ? 1 : 0
  name  = "groceryoptima-api-alerts-${var.environment}"

  tags = {
    Name = "groceryoptima-api-alerts-${var.environment}"
  }
}

# SNS Topic Subscription (Email)
resource "aws_sns_topic_subscription" "api_alerts_email" {
  count     = var.enable_detailed_monitoring && var.alarm_email != "" ? 1 : 0
  topic_arn = aws_sns_topic.api_alerts[0].arn
  protocol  = "email"
  endpoint  = var.alarm_email
}

# API Gateway Usage Plan
resource "aws_api_gateway_usage_plan" "main" {
  count       = var.create_api_gateway ? 1 : 0
  name        = "groceryoptima-usage-plan-${var.environment}"
  description = "Usage plan for GroceryOptima API"

  api_stages {
    api_id = aws_api_gateway_rest_api.main[0].id
    stage  = aws_api_gateway_deployment.main[0].stage_name
  }

  throttle_settings {
    burst_limit = var.api_throttle_burst_limit
    rate_limit  = var.api_throttle_rate_limit
  }

  quota_settings {
    limit  = var.api_quota_limit
    period = var.api_quota_period
    offset = var.api_quota_offset
  }

  tags = {
    Name = "groceryoptima-usage-plan-${var.environment}"
  }
}

# API Gateway API Key
resource "aws_api_gateway_api_key" "main" {
  count       = var.create_api_gateway && var.create_api_key ? 1 : 0
  name        = "groceryoptima-api-key-${var.environment}"
  description = "API key for GroceryOptima API access"
  enabled     = true

  tags = {
    Name = "groceryoptima-api-key-${var.environment}"
  }
}

# API Gateway Usage Plan Key
resource "aws_api_gateway_usage_plan_key" "main" {
  count         = var.create_api_gateway && var.create_api_key ? 1 : 0
  key_id        = aws_api_gateway_api_key.main[0].id
  key_type      = "API_KEY"
  usage_plan_id = aws_api_gateway_usage_plan.main[0].id
}

# ========================================
# EKS - KUBERNETES CLUSTER
# ========================================

# IAM Role for EKS Cluster
resource "aws_iam_role" "eks_cluster" {
  count = var.create_eks_cluster ? 1 : 0
  name  = "groceryoptima-eks-cluster-${var.environment}"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Action = "sts:AssumeRole"
        Effect = "Allow"
        Principal = {
          Service = "eks.amazonaws.com"
        }
      }
    ]
  })

  tags = {
    Name = "groceryoptima-eks-cluster-role-${var.environment}"
  }
}

# Attach EKS Cluster Policy
resource "aws_iam_role_policy_attachment" "eks_cluster_policy" {
  count      = var.create_eks_cluster ? 1 : 0
  role       = aws_iam_role.eks_cluster[0].name
  policy_arn = "arn:aws:iam::aws:policy/AmazonEKSClusterPolicy"
}

# Attach EKS Service Policy
resource "aws_iam_role_policy_attachment" "eks_service_policy" {
  count      = var.create_eks_cluster ? 1 : 0
  role       = aws_iam_role.eks_cluster[0].name
  policy_arn = "arn:aws:iam::aws:policy/AmazonEKSServicePolicy"
}

# IAM Role for EKS Node Group
resource "aws_iam_role" "eks_node_group" {
  count = var.create_eks_cluster ? 1 : 0
  name  = "groceryoptima-eks-node-group-${var.environment}"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Action = "sts:AssumeRole"
        Effect = "Allow"
        Principal = {
          Service = "ec2.amazonaws.com"
        }
      }
    ]
  })

  tags = {
    Name = "groceryoptima-eks-node-role-${var.environment}"
  }
}

# Attach EKS Worker Node Policy
resource "aws_iam_role_policy_attachment" "eks_worker_node_policy" {
  count      = var.create_eks_cluster ? 1 : 0
  role       = aws_iam_role.eks_node_group[0].name
  policy_arn = "arn:aws:iam::aws:policy/AmazonEKSWorkerNodePolicy"
}

# Attach EKS CNI Policy
resource "aws_iam_role_policy_attachment" "eks_cni_policy" {
  count      = var.create_eks_cluster ? 1 : 0
  role       = aws_iam_role.eks_node_group[0].name
  policy_arn = "arn:aws:iam::aws:policy/AmazonEKS_CNI_Policy"
}

# Attach EC2 Container Registry Policy
resource "aws_iam_role_policy_attachment" "eks_ec2_container_registry_policy" {
  count      = var.create_eks_cluster ? 1 : 0
  role       = aws_iam_role.eks_node_group[0].name
  policy_arn = "arn:aws:iam::aws:policy/AmazonEC2ContainerRegistryReadOnly"
}

# Attach EBS CSI Driver Policy (for persistent storage)
resource "aws_iam_role_policy_attachment" "eks_ebs_csi_policy" {
  count      = var.create_eks_cluster && var.enable_ebs_csi_driver ? 1 : 0
  role       = aws_iam_role.eks_node_group[0].name
  policy_arn = "arn:aws:iam::aws:policy/service-role/AmazonEBSCSIDriverPolicy"
}

# Custom policy for X-Ray integration (optional)
resource "aws_iam_role_policy" "eks_xray_policy" {
  count = var.create_eks_cluster && var.enable_xray ? 1 : 0
  name  = "groceryoptima-eks-xray-policy-${var.environment}"
  role  = aws_iam_role.eks_node_group[0].id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "xray:PutTraceSegments",
          "xray:PutTelemetryRecords",
          "xray:GetSamplingRules",
          "xray:GetSamplingTargets",
          "xray:GetSamplingStatisticSummaries"
        ]
        Resource = "*"
      }
    ]
  })
}

# EKS Cluster
resource "aws_eks_cluster" "main" {
  count    = var.create_eks_cluster ? 1 : 0
  name     = var.eks_cluster_name
  role_arn = aws_iam_role.eks_cluster[0].arn
  version  = var.eks_cluster_version

  vpc_config {
    subnet_ids              = aws_subnet.private[*].id
    security_group_ids      = [aws_security_group.eks_cluster.id]
    endpoint_private_access = true
    endpoint_public_access  = var.eks_endpoint_public_access
    public_access_cidrs     = var.eks_public_access_cidrs
  }

  kubernetes_network_config {
    service_ipv4_cidr = var.eks_service_ipv4_cidr
    ip_family         = var.eks_ip_family
  }

  encryption_config {
    provider {
      key_arn = var.enable_encryption ? aws_kms_key.eks[0].arn : null
    }
    resources = ["secrets"]
  }

  enabled_cluster_log_types = var.eks_enabled_cluster_log_types

  tags = {
    Name        = "groceryoptima-eks-${var.environment}"
    Environment = var.environment
    Service     = "kubernetes"
    Engine      = "eks"
  }

  depends_on = [
    aws_iam_role_policy_attachment.eks_cluster_policy,
    aws_iam_role_policy_attachment.eks_service_policy,
    aws_vpc.main,
    aws_subnet.private
  ]
}

# KMS Key for EKS Encryption
resource "aws_kms_key" "eks" {
  count                   = var.create_eks_cluster && var.enable_encryption ? 1 : 0
  description             = "KMS key for EKS cluster encryption"
  deletion_window_in_days = 30

  tags = {
    Name = "groceryoptima-eks-key-${var.environment}"
  }
}

resource "aws_kms_alias" "eks" {
  count         = var.create_eks_cluster && var.enable_encryption ? 1 : 0
  name          = "alias/groceryoptima-eks-${var.environment}"
  target_key_id = aws_kms_key.eks[0].key_id
}

# EKS Node Group
resource "aws_eks_node_group" "main" {
  count           = var.create_eks_cluster ? 1 : 0
  cluster_name    = aws_eks_cluster.main[0].name
  node_group_name = "groceryoptima-node-group-${var.environment}"
  node_role_arn   = aws_iam_role.eks_node_group[0].arn
  subnet_ids      = aws_subnet.private[*].id

  scaling_config {
    desired_size = var.eks_node_desired_capacity
    max_size     = var.eks_node_max_size
    min_size     = var.eks_node_min_size
  }

  instance_types = var.eks_node_instance_types

  capacity_type = var.eks_capacity_type

  update_config {
    max_unavailable = var.eks_max_unavailable
  }

  remote_access {
    ec2_ssh_key               = var.eks_ssh_key_name
    source_security_group_ids = [aws_security_group.eks_nodes.id]
  }

  ami_type = var.eks_ami_type

  disk_size = var.eks_node_disk_size

  force_update_version = false

  labels = {
    Environment = var.environment
    NodeGroup   = "main"
  }

  tags = {
    Name        = "groceryoptima-eks-node-group-${var.environment}"
    Environment = var.environment
    Service     = "kubernetes"
    NodeGroup   = "main"
  }

  depends_on = [
    aws_iam_role_policy_attachment.eks_worker_node_policy,
    aws_iam_role_policy_attachment.eks_cni_policy,
    aws_iam_role_policy_attachment.eks_ec2_container_registry_policy,
    aws_eks_cluster.main
  ]
}

# EKS Add-ons
resource "aws_eks_addon" "vpc_cni" {
  count             = var.create_eks_cluster && var.enable_eks_addons ? 1 : 0
  cluster_name      = aws_eks_cluster.main[0].name
  addon_name        = "vpc-cni"
  addon_version     = var.vpc_cni_addon_version
  resolve_conflicts = "OVERWRITE"
}

resource "aws_eks_addon" "coredns" {
  count             = var.create_eks_cluster && var.enable_eks_addons ? 1 : 0
  cluster_name      = aws_eks_cluster.main[0].name
  addon_name        = "coredns"
  addon_version     = var.coredns_addon_version
  resolve_conflicts = "OVERWRITE"
}

resource "aws_eks_addon" "kube_proxy" {
  count             = var.create_eks_cluster && var.enable_eks_addons ? 1 : 0
  cluster_name      = aws_eks_cluster.main[0].name
  addon_name        = "kube-proxy"
  addon_version     = var.kube_proxy_addon_version
  resolve_conflicts = "OVERWRITE"
}

resource "aws_eks_addon" "ebs_csi_driver" {
  count             = var.create_eks_cluster && var.enable_eks_addons && var.enable_ebs_csi_driver ? 1 : 0
  cluster_name      = aws_eks_cluster.main[0].name
  addon_name        = "aws-ebs-csi-driver"
  addon_version     = var.ebs_csi_driver_addon_version
  resolve_conflicts = "OVERWRITE"

  service_account_role_arn = var.enable_ebs_csi_driver ? aws_iam_role.eks_ebs_csi_driver[0].arn : null
}

# IAM Role for EBS CSI Driver
resource "aws_iam_role" "eks_ebs_csi_driver" {
  count = var.create_eks_cluster && var.enable_ebs_csi_driver ? 1 : 0
  name  = "groceryoptima-eks-ebs-csi-driver-${var.environment}"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Action = "sts:AssumeRole"
        Effect = "Allow"
        Principal = {
          Service = "eks.amazonaws.com"
        }
      }
    ]
  })

  tags = {
    Name = "groceryoptima-eks-ebs-csi-driver-role-${var.environment}"
  }
}

# Attach EBS CSI Driver Policy to the role
resource "aws_iam_role_policy_attachment" "eks_ebs_csi_driver_policy" {
  count      = var.create_eks_cluster && var.enable_ebs_csi_driver ? 1 : 0
  role       = aws_iam_role.eks_ebs_csi_driver[0].name
  policy_arn = "arn:aws:iam::aws:policy/service-role/AmazonEBSCSIDriverPolicy"
}

# CloudWatch Alarms for EKS
resource "aws_cloudwatch_metric_alarm" "eks_cpu" {
  count               = var.enable_detailed_monitoring && var.create_eks_cluster ? 1 : 0
  alarm_name          = "groceryoptima-eks-cpu-${var.environment}"
  comparison_operator = "GreaterThanThreshold"
  evaluation_periods  = "2"
  metric_name         = "CPUUtilization"
  namespace           = "AWS/EC2"
  period              = "300"
  statistic           = "Average"
  threshold           = "80"
  alarm_description   = "EKS node CPU utilization is too high"
  alarm_actions       = var.enable_detailed_monitoring ? [aws_sns_topic.eks_alerts[0].arn] : []

  dimensions = {
    ClusterName = var.eks_cluster_name
  }

  tags = {
    Name = "groceryoptima-eks-cpu-alarm-${var.environment}"
  }
}

resource "aws_cloudwatch_metric_alarm" "eks_memory" {
  count               = var.enable_detailed_monitoring && var.create_eks_cluster ? 1 : 0
  alarm_name          = "groceryoptima-eks-memory-${var.environment}"
  comparison_operator = "GreaterThanThreshold"
  evaluation_periods  = "2"
  metric_name         = "MemoryUtilization"
  namespace           = "AWS/EC2"
  period              = "300"
  statistic           = "Average"
  threshold           = "80"
  alarm_description   = "EKS node memory utilization is too high"
  alarm_actions       = var.enable_detailed_monitoring ? [aws_sns_topic.eks_alerts[0].arn] : []

  dimensions = {
    ClusterName = var.eks_cluster_name
  }

  tags = {
    Name = "groceryoptima-eks-memory-alarm-${var.environment}"
  }
}

resource "aws_cloudwatch_metric_alarm" "eks_cluster_failed_nodes" {
  count               = var.enable_detailed_monitoring && var.create_eks_cluster ? 1 : 0
  alarm_name          = "groceryoptima-eks-failed-nodes-${var.environment}"
  comparison_operator = "GreaterThanThreshold"
  evaluation_periods  = "1"
  metric_name         = "ClusterFailedNodeCount"
  namespace           = "AWS/EKS"
  period              = "300"
  statistic           = "Average"
  threshold           = "0"
  alarm_description   = "EKS cluster has failed nodes"
  alarm_actions       = var.enable_detailed_monitoring ? [aws_sns_topic.eks_alerts[0].arn] : []

  dimensions = {
    ClusterName = var.eks_cluster_name
  }

  tags = {
    Name = "groceryoptima-eks-failed-nodes-alarm-${var.environment}"
  }
}

# SNS Topic for EKS Alerts
resource "aws_sns_topic" "eks_alerts" {
  count = var.enable_detailed_monitoring && var.create_eks_cluster ? 1 : 0
  name  = "groceryoptima-eks-alerts-${var.environment}"

  tags = {
    Name = "groceryoptima-eks-alerts-${var.environment}"
  }
}

# SNS Topic Subscription (Email)
resource "aws_sns_topic_subscription" "eks_alerts_email" {
  count     = var.enable_detailed_monitoring && var.create_eks_cluster && var.alarm_email != "" ? 1 : 0
  topic_arn = aws_sns_topic.eks_alerts[0].arn
  protocol  = "email"
  endpoint  = var.alarm_email
}

# ========================================
# COGNITO - USER AUTHENTICATION & AUTHORIZATION
# ========================================

# Cognito User Pool
resource "aws_cognito_user_pool" "main" {
  count = var.create_cognito_user_pool ? 1 : 0
  name  = var.cognito_user_pool_name

  # Basic configuration
  username_attributes      = var.cognito_username_attributes
  auto_verified_attributes = var.cognito_auto_verified_attributes
  mfa_configuration        = var.cognito_mfa_configuration

  # Password policy
  password_policy {
    minimum_length                   = var.cognito_password_minimum_length
    require_uppercase               = var.cognito_password_require_uppercase
    require_lowercase               = var.cognito_password_require_lowercase
    require_numbers                 = var.cognito_password_require_numbers
    require_symbols                 = var.cognito_password_require_symbols
    temporary_password_validity_days = var.cognito_temporary_password_validity_days
  }

  # Device tracking
  device_configuration {
    challenge_required_on_new_device      = var.cognito_device_challenge_required
    device_only_remembered_on_user_prompt = var.cognito_device_only_remembered_on_user_prompt
  }

  # Schema attributes
  dynamic "schema" {
    for_each = var.cognito_custom_attributes
    content {
      name                     = schema.value.name
      attribute_data_type      = schema.value.attribute_data_type
      developer_only_attribute = schema.value.developer_only_attribute
      mutable                  = schema.value.mutable
      required                 = schema.value.required
    }
  }

  # Verification message template
  verification_message_template {
    default_email_option = var.cognito_verification_email_option
    email_subject        = var.cognito_verification_email_subject
    email_message        = var.cognito_verification_email_message
    sms_message          = var.cognito_verification_sms_message
  }

  # User pool add-ons
  dynamic "user_pool_add_ons" {
    for_each = var.enable_cognito_advanced_security ? [1] : []
    content {
      advanced_security_mode = var.cognito_advanced_security_mode
    }
  }

  # Tags
  tags = {
    Name        = "groceryoptima-cognito-user-pool-${var.environment}"
    Environment = var.environment
    Service     = "cognito"
    Component   = "user-pool"
  }
}

# Cognito User Pool Domain
resource "aws_cognito_user_pool_domain" "main" {
  count        = var.create_cognito_user_pool && var.cognito_create_domain ? 1 : 0
  domain       = var.cognito_domain
  user_pool_id = aws_cognito_user_pool.main[0].id

  # CloudFront certificate (optional)
  dynamic "certificate_arn" {
    for_each = var.cognito_certificate_arn != "" ? [var.cognito_certificate_arn] : []
    content {
      certificate_arn = certificate_arn.value
    }
  }
}

# Cognito User Pool Client
resource "aws_cognito_user_pool_client" "main" {
  count = var.create_cognito_user_pool ? 1 : 0

  name                   = var.cognito_user_pool_client_name
  user_pool_id          = aws_cognito_user_pool.main[0].id
  generate_secret       = var.cognito_client_generate_secret
  explicit_auth_flows   = var.cognito_explicit_auth_flows

  # Token validity
  access_token_validity  = var.cognito_access_token_validity_hours
  id_token_validity      = var.cognito_id_token_validity_hours
  refresh_token_validity = var.cognito_refresh_token_validity_days

  # Token validity units
  token_validity_units {
    access_token  = "hours"
    id_token      = "hours"
    refresh_token = "days"
  }

  # OAuth configuration
  allowed_oauth_flows                  = var.cognito_allowed_oauth_flows
  allowed_oauth_flows_user_pool_client = var.cognito_allowed_oauth_flows_user_pool_client
  allowed_oauth_scopes                 = var.cognito_allowed_oauth_scopes
  callback_urls                        = var.cognito_callback_urls
  logout_urls                          = var.cognito_logout_urls

  # Supported identity providers
  supported_identity_providers = var.cognito_supported_identity_providers

  # Read/write attributes
  read_attributes  = var.cognito_read_attributes
  write_attributes = var.cognito_write_attributes

  # Prevent user existence errors
  prevent_user_existence_errors = var.cognito_prevent_user_existence_errors

  # Analytics configuration
  dynamic "analytics_configuration" {
    for_each = var.cognito_enable_pinpoint ? [1] : []
    content {
      application_id   = var.cognito_pinpoint_application_id
      external_id      = var.cognito_pinpoint_external_id
      role_arn         = aws_iam_role.cognito_pinpoint[0].arn
      user_data_shared = var.cognito_pinpoint_user_data_shared
    }
  }

  # Device configuration
  dynamic "device_configuration" {
    for_each = var.cognito_enable_device_tracking ? [1] : []
    content {
      challenge_required_on_new_device      = var.cognito_device_challenge_required
      device_only_remembered_on_user_prompt = var.cognito_device_only_remembered_on_user_prompt
    }
  }
}

# Cognito Identity Pool
resource "aws_cognito_identity_pool" "main" {
  count = var.create_cognito_identity_pool ? 1 : 0

  identity_pool_name               = var.cognito_identity_pool_name
  allow_unauthenticated_identities = var.cognito_allow_unauthenticated_identities
  allow_classic_flow               = var.cognito_allow_classic_flow

  # Cognito user pool as identity provider
  dynamic "cognito_identity_providers" {
    for_each = var.create_cognito_user_pool ? [1] : []
    content {
      client_id               = aws_cognito_user_pool_client.main[0].id
      provider_name           = aws_cognito_user_pool.main[0].endpoint
      server_side_token_check = var.cognito_server_side_token_check
    }
  }

  # OpenID Connect providers
  dynamic "openid_connect_provider_arns" {
    for_each = var.cognito_openid_connect_provider_arns
    content {
      arn = openid_connect_provider_arns.value
    }
  }

  # SAML providers
  dynamic "saml_provider_arns" {
    for_each = var.cognito_saml_provider_arns
    content {
      arn = saml_provider_arns.value
    }
  }

  # Developer provider name
  dynamic "developer_provider_name" {
    for_each = var.cognito_developer_provider_name != "" ? [var.cognito_developer_provider_name] : []
    content {
      developer_provider_name = developer_provider_name.value
    }
  }

  # Tags
  tags = {
    Name        = "groceryoptima-cognito-identity-pool-${var.environment}"
    Environment = var.environment
    Service     = "cognito"
    Component   = "identity-pool"
  }
}

# IAM Role for Cognito Authenticated Users
resource "aws_iam_role" "cognito_authenticated" {
  count = var.create_cognito_identity_pool ? 1 : 0

  name = "groceryoptima-cognito-authenticated-${var.environment}"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Principal = {
          Federated = "cognito-identity.amazonaws.com"
        }
        Action = "sts:AssumeRoleWithWebIdentity"
        Condition = {
          StringEquals = {
            "cognito-identity.amazonaws.com:aud" = aws_cognito_identity_pool.main[0].id
          }
          "ForAnyValue:StringLike" = {
            "cognito-identity.amazonaws.com:amr" = "authenticated"
          }
        }
      }
    ]
  })

  # Attach managed policy for authenticated users
  managed_policy_arns = var.cognito_authenticated_user_policies

  tags = {
    Name = "groceryoptima-cognito-authenticated-role-${var.environment}"
  }
}

# IAM Role for Cognito Unauthenticated Users
resource "aws_iam_role" "cognito_unauthenticated" {
  count = var.create_cognito_identity_pool && var.cognito_allow_unauthenticated_identities ? 1 : 0

  name = "groceryoptima-cognito-unauthenticated-${var.environment}"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Principal = {
          Federated = "cognito-identity.amazonaws.com"
        }
        Action = "sts:AssumeRoleWithWebIdentity"
        Condition = {
          StringEquals = {
            "cognito-identity.amazonaws.com:aud" = aws_cognito_identity_pool.main[0].id
          }
          "ForAnyValue:StringLike" = {
            "cognito-identity.amazonaws.com:amr" = "unauthenticated"
          }
        }
      }
    ]
  })

  # Attach managed policy for unauthenticated users
  managed_policy_arns = var.cognito_unauthenticated_user_policies

  tags = {
    Name = "groceryoptima-cognito-unauthenticated-role-${var.environment}"
  }
}

# Attach roles to identity pool
resource "aws_cognito_identity_pool_roles_attachment" "main" {
  count = var.create_cognito_identity_pool ? 1 : 0

  identity_pool_id = aws_cognito_identity_pool.main[0].id

  roles = {
    authenticated   = aws_iam_role.cognito_authenticated[0].arn
    unauthenticated = var.cognito_allow_unauthenticated_identities ? aws_iam_role.cognito_unauthenticated[0].arn : null
  }
}

# Cognito Resource Server for API access
resource "aws_cognito_resource_server" "main" {
  count = var.create_cognito_resource_server ? 1 : 0

  identifier = var.cognito_resource_server_identifier
  name       = var.cognito_resource_server_name
  user_pool_id = aws_cognito_user_pool.main[0].id

  # Custom scopes
  dynamic "scope" {
    for_each = var.cognito_resource_server_scopes
    content {
      scope_name        = scope.value.scope_name
      scope_description = scope.value.scope_description
    }
  }
}

# IAM Role for Cognito Pinpoint Analytics (optional)
resource "aws_iam_role" "cognito_pinpoint" {
  count = var.create_cognito_user_pool && var.cognito_enable_pinpoint ? 1 : 0

  name = "groceryoptima-cognito-pinpoint-${var.environment}"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Principal = {
          Service = "cognito-idp.amazonaws.com"
        }
        Action = "sts:AssumeRole"
      }
    ]
  })

  managed_policy_arns = [
    "arn:aws:iam::aws:policy/service-role/AmazonCognitoIdpServiceRole"
  ]

  tags = {
    Name = "groceryoptima-cognito-pinpoint-role-${var.environment}"
  }
}

# CloudWatch Alarms for Cognito
resource "aws_cloudwatch_metric_alarm" "cognito_sign_in_failures" {
  count               = var.enable_detailed_monitoring && var.create_cognito_user_pool ? 1 : 0
  alarm_name          = "groceryoptima-cognito-sign-in-failures-${var.environment}"
  comparison_operator = "GreaterThanThreshold"
  evaluation_periods  = "5"
  metric_name         = "SignInFailures"
  namespace           = "AWS/Cognito"
  period              = "300"
  statistic           = "Sum"
  threshold           = "10"
  alarm_description   = "Cognito sign-in failures exceeded threshold"
  alarm_actions       = var.enable_detailed_monitoring ? [aws_sns_topic.cognito_alerts[0].arn] : []

  dimensions = {
    UserPool = var.cognito_user_pool_name
  }

  tags = {
    Name = "groceryoptima-cognito-sign-in-failures-alarm-${var.environment}"
  }
}

resource "aws_cloudwatch_metric_alarm" "cognito_sign_ups" {
  count               = var.enable_detailed_monitoring && var.create_cognito_user_pool ? 1 : 0
  alarm_name          = "groceryoptima-cognito-sign-ups-${var.environment}"
  comparison_operator = "GreaterThanThreshold"
  evaluation_periods  = "1"
  metric_name         = "SignUps"
  namespace           = "AWS/Cognito"
  period              = "300"
  statistic           = "Sum"
  threshold           = "100"
  alarm_description   = "High volume of user sign-ups detected"
  alarm_actions       = var.enable_detailed_monitoring ? [aws_sns_topic.cognito_alerts[0].arn] : []

  dimensions = {
    UserPool = var.cognito_user_pool_name
  }

  tags = {
    Name = "groceryoptima-cognito-sign-ups-alarm-${var.environment}"
  }
}

resource "aws_cloudwatch_metric_alarm" "cognito_compromised_credentials" {
  count               = var.enable_detailed_monitoring && var.create_cognito_user_pool && var.enable_cognito_advanced_security ? 1 : 0
  alarm_name          = "groceryoptima-cognito-compromised-credentials-${var.environment}"
  comparison_operator = "GreaterThanThreshold"
  evaluation_periods  = "1"
  metric_name         = "CompromisedCredentialsRisk"
  namespace           = "AWS/Cognito"
  period              = "300"
  statistic           = "Sum"
  threshold           = "0"
  alarm_description   = "Compromised credentials detected"
  alarm_actions       = var.enable_detailed_monitoring ? [aws_sns_topic.cognito_alerts[0].arn] : []

  dimensions = {
    UserPool = var.cognito_user_pool_name
  }

  tags = {
    Name = "groceryoptima-cognito-compromised-credentials-alarm-${var.environment}"
  }
}

# SNS Topic for Cognito Alerts
resource "aws_sns_topic" "cognito_alerts" {
  count = var.enable_detailed_monitoring && var.create_cognito_user_pool ? 1 : 0
  name  = "groceryoptima-cognito-alerts-${var.environment}"

  tags = {
    Name = "groceryoptima-cognito-alerts-${var.environment}"
  }
}

# SNS Topic Subscription (Email)
resource "aws_sns_topic_subscription" "cognito_alerts_email" {
  count     = var.enable_detailed_monitoring && var.create_cognito_user_pool && var.alarm_email != "" ? 1 : 0
  topic_arn = aws_sns_topic.cognito_alerts[0].arn
  protocol  = "email"
  endpoint  = var.alarm_email
}

# Custom Lambda function for Cognito triggers (optional)
resource "aws_lambda_function" "cognito_post_authentication" {
  count = var.create_cognito_user_pool && var.cognito_enable_post_authentication_trigger ? 1 : 0

  filename         = data.archive_file.cognito_lambda[0].output_path
  function_name    = "groceryoptima-cognito-post-auth-${var.environment}"
  role             = aws_iam_role.cognito_lambda[0].arn
  handler          = "index.handler"
  runtime          = "nodejs18.x"
  source_code_hash = data.archive_file.cognito_lambda[0].output_base64sha256

  environment {
    variables = {
      USER_POOL_ID = aws_cognito_user_pool.main[0].id
      REGION       = var.aws_region
    }
  }

  tags = {
    Name = "groceryoptima-cognito-post-auth-${var.environment}"
  }
}

# Data source for Lambda deployment package
data "archive_file" "cognito_lambda" {
  count       = var.create_cognito_user_pool && var.cognito_enable_post_authentication_trigger ? 1 : 0
  type        = "zip"
  source_dir  = "${path.module}/lambda/cognito-post-auth"
  output_path = "${path.module}/lambda/cognito-post-auth.zip"
}

# IAM Role for Cognito Lambda
resource "aws_iam_role" "cognito_lambda" {
  count = var.create_cognito_user_pool && var.cognito_enable_post_authentication_trigger ? 1 : 0

  name = "groceryoptima-cognito-lambda-${var.environment}"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Principal = {
          Service = "lambda.amazonaws.com"
        }
        Action = "sts:AssumeRole"
      }
    ]
  })

  managed_policy_arns = [
    "arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole"
  ]

  inline_policy {
    name = "cognito-lambda-policy"
    policy = jsonencode({
      Version = "2012-10-17"
      Statement = [
        {
          Effect = "Allow"
          Action = [
            "cognito-idp:AdminUpdateUserAttributes",
            "cognito-idp:AdminGetUser"
          ]
          Resource = aws_cognito_user_pool.main[0].arn
        }
      ]
    })
  }

  tags = {
    Name = "groceryoptima-cognito-lambda-role-${var.environment}"
  }
}

# Attach Lambda to Cognito User Pool
resource "aws_lambda_permission" "cognito_lambda" {
  count         = var.create_cognito_user_pool && var.cognito_enable_post_authentication_trigger ? 1 : 0
  statement_id  = "AllowCognitoInvoke"
  action        = "lambda:InvokeFunction"
  function_name = aws_lambda_function.cognito_post_authentication[0].function_name
  principal     = "cognito-idp.amazonaws.com"
  source_arn    = aws_cognito_user_pool.main[0].arn
}

# Outputs
output "bedrock_agent_core_role_arn" {
  description = "ARN of the Bedrock AgentCore service role"
  value       = aws_iam_role.bedrock_agent_core_role.arn
}

output "agent_development_role_arn" {
  description = "ARN of the agent development role"
  value       = aws_iam_role.agent_development_role.arn
}

output "engineering_group_name" {
  description = "Name of the engineering IAM group"
  value       = aws_iam_group.engineering_group.name
}

output "agent_artifacts_bucket_name" {
  description = "Name of the S3 bucket for agent artifacts"
  value       = aws_s3_bucket.agent_artifacts.bucket
}

output "account_id" {
  description = "AWS Account ID"
  value       = data.aws_caller_identity.current.account_id
}

output "region" {
  description = "AWS Region"
  value       = var.aws_region
}

# ========================================
# SECRETS MANAGER - API KEYS & SENSITIVE CONFIGURATION
# ========================================

# Secrets Manager Secrets
resource "aws_secretsmanager_secret" "api_keys" {
  count = var.create_secrets_manager ? 1 : 0
  name  = "groceryoptima/api-keys-${var.environment}"

  description = "API keys and sensitive configuration for GroceryOptima application"

  # KMS Key for encryption
  kms_key_id = var.enable_encryption ? aws_kms_key.secrets[0].arn : null

  # Replication configuration for disaster recovery
  dynamic "replica" {
    for_each = var.secrets_replica_regions
    content {
      region = replica.value
    }
  }

  tags = {
    Name        = "groceryoptima-api-keys-${var.environment}"
    Environment = var.environment
    Service     = "secrets-manager"
    Component   = "api-keys"
  }
}

resource "aws_secretsmanager_secret" "database_credentials" {
  count = var.create_secrets_manager ? 1 : 0
  name  = "groceryoptima/database-credentials-${var.environment}"

  description = "Database credentials and connection information for GroceryOptima"

  kms_key_id = var.enable_encryption ? aws_kms_key.secrets[0].arn : null

  dynamic "replica" {
    for_each = var.secrets_replica_regions
    content {
      region = replica.value
    }
  }

  tags = {
    Name        = "groceryoptima-db-credentials-${var.environment}"
    Environment = var.environment
    Service     = "secrets-manager"
    Component   = "database"
  }
}

resource "aws_secretsmanager_secret" "agent_configurations" {
  count = var.create_secrets_manager ? 1 : 0
  name  = "groceryoptima/agent-configurations-${var.environment}"

  description = "Agent configurations and API keys for MCP agents"

  kms_key_id = var.enable_encryption ? aws_kms_key.secrets[0].arn : null

  dynamic "replica" {
    for_each = var.secrets_replica_regions
    content {
      region = replica.value
    }
  }

  tags = {
    Name        = "groceryoptima-agent-config-${var.environment}"
    Environment = var.environment
    Service     = "secrets-manager"
    Component   = "agents"
  }
}

resource "aws_secretsmanager_secret" "third_party_integrations" {
  count = var.create_secrets_manager ? 1 : 0
  name  = "groceryoptima/third-party-integrations-${var.environment}"

  description = "Third-party service integrations and API credentials"

  kms_key_id = var.enable_encryption ? aws_kms_key.secrets[0].arn : null

  dynamic "replica" {
    for_each = var.secrets_replica_regions
    content {
      region = replica.value
    }
  }

  tags = {
    Name        = "groceryoptima-3rd-party-${var.environment}"
    Environment = var.environment
    Service     = "secrets-manager"
    Component   = "integrations"
  }
}

# Secrets Manager Secret Versions with initial values
resource "aws_secretsmanager_secret_version" "api_keys" {
  count = var.create_secrets_manager ? 1 : 0

  secret_id = aws_secretsmanager_secret.api_keys[0].id
  secret_string = jsonencode({
    google_maps_api_key     = var.google_maps_api_key != "" ? var.google_maps_api_key : "placeholder-key-replace-in-production"
    openai_api_key         = var.openai_api_key != "" ? var.openai_api_key : "placeholder-key-replace-in-production"
    bedrock_agent_api_key  = var.bedrock_agent_api_key != "" ? var.bedrock_agent_api_key : "placeholder-key-replace-in-production"
    jwt_secret             = var.jwt_secret != "" ? var.jwt_secret : "placeholder-jwt-secret-replace-in-production"
    encryption_key         = var.encryption_key != "" ? var.encryption_key : "placeholder-encryption-key-replace-in-production"
    webhook_secret         = var.webhook_secret != "" ? var.webhook_secret : "placeholder-webhook-secret-replace-in-production"
    slack_webhook_url      = var.slack_webhook_url != "" ? var.slack_webhook_url : "placeholder-slack-webhook-replace-in-production"
    datadog_api_key        = var.datadog_api_key != "" ? var.datadog_api_key : "placeholder-datadog-key-replace-in-production"
  })
}

resource "aws_secretsmanager_secret_version" "database_credentials" {
  count = var.create_secrets_manager ? 1 : 0

  secret_id = aws_secretsmanager_secret.database_credentials[0].id
  secret_string = jsonencode({
    username            = var.rds_master_username
    password            = random_password.database[0].result
    host                = aws_db_instance.main[0].address
    port                = var.rds_port
    database_name       = var.rds_database_name
    connection_string   = "postgresql://${var.rds_master_username}:${random_password.database[0].result}@${aws_db_instance.main[0].address}:${var.rds_port}/${var.rds_database_name}"
    ssl_mode           = "require"
    ssl_cert_path      = var.rds_ssl_cert_path
  })
}

resource "aws_secretsmanager_secret_version" "agent_configurations" {
  count = var.create_secrets_manager ? 1 : 0

  secret_id = aws_secretsmanager_secret.agent_configurations[0].id
  secret_string = jsonencode({
    item_parser_agent = {
      model_endpoint     = var.item_parser_model_endpoint != "" ? var.item_parser_model_endpoint : "placeholder-endpoint"
      api_key           = var.item_parser_api_key != "" ? var.item_parser_api_key : "placeholder-key"
      confidence_threshold = var.item_parser_confidence_threshold
    }
    catalog_matching_agent = {
      opensearch_endpoint = aws_opensearch_domain.main[0].endpoint
      similarity_threshold = var.catalog_matching_similarity_threshold
      cache_ttl          = var.catalog_matching_cache_ttl
    }
    price_availability_agent = {
      store_apis         = var.price_availability_store_apis
      cache_ttl          = var.price_availability_cache_ttl
      rate_limits        = var.price_availability_rate_limits
    }
    routing_cost_agent = {
      maps_api_key       = var.google_maps_api_key != "" ? var.google_maps_api_key : "placeholder-key"
      fuel_cost_per_gallon = var.routing_fuel_cost_per_gallon
      vehicle_efficiency = var.routing_vehicle_efficiency
    }
    multi_store_optimization_agent = {
      max_stores         = var.multi_store_max_stores
      optimization_timeout = var.multi_store_optimization_timeout
      parallel_processing = var.multi_store_parallel_processing
    }
    store_integration_agent = {
      supported_stores   = var.store_integration_supported_stores
      api_timeouts       = var.store_integration_api_timeouts
      retry_attempts     = var.store_integration_retry_attempts
    }
    orchestration_agent = {
      max_concurrent_agents = var.orchestration_max_concurrent_agents
      timeout_seconds      = var.orchestration_timeout_seconds
      retry_policy         = var.orchestration_retry_policy
    }
  })
}

resource "aws_secretsmanager_secret_version" "third_party_integrations" {
  count = var.create_secrets_manager ? 1 : 0

  secret_id = aws_secretsmanager_secret.third_party_integrations[0].id
  secret_string = jsonencode({
    stripe = {
      publishable_key = var.stripe_publishable_key != "" ? var.stripe_publishable_key : "placeholder-stripe-key"
      secret_key      = var.stripe_secret_key != "" ? var.stripe_secret_key : "placeholder-stripe-secret"
      webhook_secret  = var.stripe_webhook_secret != "" ? var.stripe_webhook_secret : "placeholder-webhook-secret"
    }
    sendgrid = {
      api_key         = var.sendgrid_api_key != "" ? var.sendgrid_api_key : "placeholder-sendgrid-key"
      from_email      = var.sendgrid_from_email != "" ? var.sendgrid_from_email : "noreply@groceryoptima.com"
      from_name       = var.sendgrid_from_name != "" ? var.sendgrid_from_name : "GroceryOptima"
    }
    twilio = {
      account_sid     = var.twilio_account_sid != "" ? var.twilio_account_sid : "placeholder-twilio-sid"
      auth_token      = var.twilio_auth_token != "" ? var.twilio_auth_token : "placeholder-twilio-token"
      phone_number    = var.twilio_phone_number != "" ? var.twilio_phone_number : "+1234567890"
    }
    redis = {
      host            = aws_elasticache_cluster.main[0].cache_nodes[0].address
      port            = aws_elasticache_cluster.main[0].cache_nodes[0].port
      password        = var.redis_password != "" ? var.redis_password : "placeholder-redis-password"
      tls_enabled     = var.redis_transit_encryption_enabled
    }
    opensearch = {
      endpoint        = aws_opensearch_domain.main[0].endpoint
      username        = var.opensearch_master_username != "" ? var.opensearch_master_username : "placeholder-username"
      password        = var.opensearch_master_password != "" ? var.opensearch_master_password : "placeholder-password"
      region          = var.aws_region
    }
  })
}

# KMS Key for Secrets Manager Encryption
resource "aws_kms_key" "secrets" {
  count                   = var.create_secrets_manager && var.enable_encryption ? 1 : 0
  description             = "KMS key for Secrets Manager encryption"
  deletion_window_in_days = 30

  # Enable key rotation
  enable_key_rotation = var.secrets_key_rotation_enabled

  # Key policy for cross-account access
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid    = "Enable IAM User Permissions"
        Effect = "Allow"
        Principal = {
          AWS = "arn:aws:iam::${data.aws_caller_identity.current.account_id}:root"
        }
        Action   = "kms:*"
        Resource = "*"
      },
      {
        Sid    = "Allow Secrets Manager to use the key"
        Effect = "Allow"
        Principal = {
          Service = "secretsmanager.amazonaws.com"
        }
        Action = [
          "kms:Decrypt",
          "kms:GenerateDataKey"
        ]
        Resource = "*"
        Condition = {
          StringEquals = {
            "kms:ViaService" = "secretsmanager.${var.aws_region}.amazonaws.com"
          }
        }
      }
    ]
  })

  tags = {
    Name = "groceryoptima-secrets-key-${var.environment}"
  }
}

resource "aws_kms_alias" "secrets" {
  count         = var.create_secrets_manager && var.enable_encryption ? 1 : 0
  name          = "alias/groceryoptima-secrets-${var.environment}"
  target_key_id = aws_kms_key.secrets[0].key_id
}

# IAM Policies for Secrets Access
resource "aws_iam_policy" "secrets_read_policy" {
  count = var.create_secrets_manager ? 1 : 0

  name        = "groceryoptima-secrets-read-policy-${var.environment}"
  description = "Policy for reading secrets from Secrets Manager"

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "secretsmanager:GetSecretValue",
          "secretsmanager:DescribeSecret"
        ]
        Resource = [
          aws_secretsmanager_secret.api_keys[0].arn,
          aws_secretsmanager_secret.database_credentials[0].arn,
          aws_secretsmanager_secret.agent_configurations[0].arn,
          aws_secretsmanager_secret.third_party_integrations[0].arn
        ]
      },
      {
        Effect = "Allow"
        Action = [
          "kms:Decrypt"
        ]
        Resource = var.enable_encryption ? aws_kms_key.secrets[0].arn : null
        Condition = {
          StringEquals = {
            "kms:ViaService" = "secretsmanager.${var.aws_region}.amazonaws.com"
          }
        }
      }
    ]
  })
}

resource "aws_iam_policy" "secrets_write_policy" {
  count = var.create_secrets_manager ? 1 : 0

  name        = "groceryoptima-secrets-write-policy-${var.environment}"
  description = "Policy for writing and managing secrets"

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "secretsmanager:GetSecretValue",
          "secretsmanager:DescribeSecret",
          "secretsmanager:PutSecretValue",
          "secretsmanager:UpdateSecret",
          "secretsmanager:UpdateSecretVersionStage"
        ]
        Resource = [
          aws_secretsmanager_secret.api_keys[0].arn,
          aws_secretsmanager_secret.database_credentials[0].arn,
          aws_secretsmanager_secret.agent_configurations[0].arn,
          aws_secretsmanager_secret.third_party_integrations[0].arn
        ]
      },
      {
        Effect = "Allow"
        Action = [
          "kms:Decrypt",
          "kms:GenerateDataKey"
        ]
        Resource = var.enable_encryption ? aws_kms_key.secrets[0].arn : null
      }
    ]
  })
}

# Attach policies to engineering group
resource "aws_iam_group_policy_attachment" "secrets_read_attachment" {
  count      = var.create_secrets_manager ? 1 : 0
  group      = aws_iam_group.engineering.name
  policy_arn = aws_iam_policy.secrets_read_policy[0].arn
}

resource "aws_iam_group_policy_attachment" "secrets_write_attachment" {
  count      = var.create_secrets_manager ? 1 : 0
  group      = aws_iam_group.engineering.name
  policy_arn = aws_iam_policy.secrets_write_policy[0].arn
}

# Secrets Manager Rotation Configuration
resource "aws_secretsmanager_secret_rotation" "database_credentials" {
  count = var.create_secrets_manager && var.enable_secrets_rotation ? 1 : 0

  secret_id           = aws_secretsmanager_secret.database_credentials[0].id
  rotation_lambda_arn = aws_lambda_function.secrets_rotation[0].arn

  rotation_rules {
    automatically_after_days = var.secrets_rotation_interval_days
  }

  depends_on = [aws_lambda_permission.secrets_rotation]
}

# Lambda function for secrets rotation
resource "aws_lambda_function" "secrets_rotation" {
  count = var.create_secrets_manager && var.enable_secrets_rotation ? 1 : 0

  filename         = data.archive_file.secrets_rotation[0].output_path
  function_name    = "groceryoptima-secrets-rotation-${var.environment}"
  role             = aws_iam_role.secrets_rotation[0].arn
  handler          = "index.handler"
  runtime          = "nodejs18.x"
  source_code_hash = data.archive_file.secrets_rotation[0].output_base64sha256

  environment {
    variables = {
      SECRETS_MANAGER_ENDPOINT = "https://secretsmanager.${var.aws_region}.amazonaws.com"
      DATABASE_HOST           = aws_db_instance.main[0].address
      DATABASE_PORT           = var.rds_port
      DATABASE_NAME           = var.rds_database_name
    }
  }

  tags = {
    Name = "groceryoptima-secrets-rotation-${var.environment}"
  }
}

# Data source for Lambda deployment package
data "archive_file" "secrets_rotation" {
  count       = var.create_secrets_manager && var.enable_secrets_rotation ? 1 : 0
  type        = "zip"
  source_dir  = "${path.module}/lambda/secrets-rotation"
  output_path = "${path.module}/lambda/secrets-rotation.zip"
}

# IAM Role for Secrets Rotation Lambda
resource "aws_iam_role" "secrets_rotation" {
  count = var.create_secrets_manager && var.enable_secrets_rotation ? 1 : 0

  name = "groceryoptima-secrets-rotation-role-${var.environment}"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Principal = {
          Service = "lambda.amazonaws.com"
        }
        Action = "sts:AssumeRole"
      }
    ]
  })

  managed_policy_arns = [
    "arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole"
  ]

  inline_policy {
    name = "secrets-rotation-policy"
    policy = jsonencode({
      Version = "2012-10-17"
      Statement = [
        {
          Effect = "Allow"
          Action = [
            "secretsmanager:GetSecretValue",
            "secretsmanager:PutSecretValue",
            "secretsmanager:UpdateSecretVersionStage"
          ]
          Resource = aws_secretsmanager_secret.database_credentials[0].arn
        },
        {
          Effect = "Allow"
          Action = [
            "rds:ModifyDBInstance"
          ]
          Resource = aws_db_instance.main[0].arn
        },
        {
          Effect = "Allow"
          Action = [
            "kms:Decrypt",
            "kms:GenerateDataKey"
          ]
          Resource = var.enable_encryption ? aws_kms_key.secrets[0].arn : null
        }
      ]
    })
  }

  tags = {
    Name = "groceryoptima-secrets-rotation-role-${var.environment}"
  }
}

# Lambda permission for Secrets Manager rotation
resource "aws_lambda_permission" "secrets_rotation" {
  count         = var.create_secrets_manager && var.enable_secrets_rotation ? 1 : 0
  statement_id  = "AllowSecretsManagerInvoke"
  action        = "lambda:InvokeFunction"
  function_name = aws_lambda_function.secrets_rotation[0].function_name
  principal     = "secretsmanager.amazonaws.com"
}

# CloudWatch Alarms for Secrets Manager
resource "aws_cloudwatch_metric_alarm" "secrets_rotation_failure" {
  count               = var.enable_detailed_monitoring && var.create_secrets_manager && var.enable_secrets_rotation ? 1 : 0
  alarm_name          = "groceryoptima-secrets-rotation-failure-${var.environment}"
  comparison_operator = "GreaterThanThreshold"
  evaluation_periods  = "1"
  metric_name         = "RotationFailed"
  namespace           = "AWS/SecretsManager"
  period              = "300"
  statistic           = "Sum"
  threshold           = "0"
  alarm_description   = "Secrets rotation has failed"
  alarm_actions       = var.enable_detailed_monitoring ? [aws_sns_topic.secrets_alerts[0].arn] : []

  dimensions = {
    SecretId = aws_secretsmanager_secret.database_credentials[0].name
  }

  tags = {
    Name = "groceryoptima-secrets-rotation-failure-alarm-${var.environment}"
  }
}

resource "aws_cloudwatch_metric_alarm" "secrets_access_denied" {
  count               = var.enable_detailed_monitoring && var.create_secrets_manager ? 1 : 0
  alarm_name          = "groceryoptima-secrets-access-denied-${var.environment}"
  comparison_operator = "GreaterThanThreshold"
  evaluation_periods  = "5"
  metric_name         = "AccessDenied"
  namespace           = "AWS/SecretsManager"
  period              = "300"
  statistic           = "Sum"
  threshold           = "5"
  alarm_description   = "High number of access denied errors for secrets"
  alarm_actions       = var.enable_detailed_monitoring ? [aws_sns_topic.secrets_alerts[0].arn] : []

  tags = {
    Name = "groceryoptima-secrets-access-denied-alarm-${var.environment}"
  }
}

# SNS Topic for Secrets Alerts
resource "aws_sns_topic" "secrets_alerts" {
  count = var.enable_detailed_monitoring && var.create_secrets_manager ? 1 : 0
  name  = "groceryoptima-secrets-alerts-${var.environment}"

  tags = {
    Name = "groceryoptima-secrets-alerts-${var.environment}"
  }
}

# SNS Topic Subscription (Email)
resource "aws_sns_topic_subscription" "secrets_alerts_email" {
  count     = var.enable_detailed_monitoring && var.create_secrets_manager && var.alarm_email != "" ? 1 : 0
  topic_arn = aws_sns_topic.secrets_alerts[0].arn
  protocol  = "email"
  endpoint  = var.alarm_email
}

# ========================================
# CLOUDWATCH - MONITORING & LOGGING INFRASTRUCTURE
# ========================================

# CloudWatch Log Groups for all services
resource "aws_cloudwatch_log_group" "rds_logs" {
  count             = var.create_cloudwatch_monitoring ? 1 : 0
  name              = "/aws/rds/instance/${var.rds_identifier}"
  retention_in_days = var.cloudwatch_log_retention_days
  kms_key_id        = var.enable_encryption ? aws_kms_key.cloudwatch[0].arn : null

  tags = {
    Name        = "groceryoptima-rds-logs-${var.environment}"
    Environment = var.environment
    Service     = "rds"
    Component   = "logs"
  }
}

resource "aws_cloudwatch_log_group" "redis_logs" {
  count             = var.create_cloudwatch_monitoring ? 1 : 0
  name              = "/aws/elasticache/cluster/${var.redis_cluster_id}"
  retention_in_days = var.cloudwatch_log_retention_days
  kms_key_id        = var.enable_encryption ? aws_kms_key.cloudwatch[0].arn : null

  tags = {
    Name        = "groceryoptima-redis-logs-${var.environment}"
    Environment = var.environment
    Service     = "redis"
    Component   = "logs"
  }
}

resource "aws_cloudwatch_log_group" "opensearch_logs" {
  count             = var.create_cloudwatch_monitoring ? 1 : 0
  name              = "/aws/opensearch/domain/${var.opensearch_domain_name}"
  retention_in_days = var.cloudwatch_log_retention_days
  kms_key_id        = var.enable_encryption ? aws_kms_key.cloudwatch[0].arn : null

  tags = {
    Name        = "groceryoptima-opensearch-logs-${var.environment}"
    Environment = var.environment
    Service     = "opensearch"
    Component   = "logs"
  }
}

resource "aws_cloudwatch_log_group" "eks_logs" {
  count             = var.create_cloudwatch_monitoring && var.create_eks_cluster ? 1 : 0
  name              = "/aws/eks/${var.eks_cluster_name}/cluster"
  retention_in_days = var.cloudwatch_log_retention_days
  kms_key_id        = var.enable_encryption ? aws_kms_key.cloudwatch[0].arn : null

  tags = {
    Name        = "groceryoptima-eks-logs-${var.environment}"
    Environment = var.environment
    Service     = "eks"
    Component   = "logs"
  }
}

resource "aws_cloudwatch_log_group" "api_gateway_logs" {
  count             = var.create_cloudwatch_monitoring && var.create_api_gateway ? 1 : 0
  name              = "/aws/api-gateway/${var.api_gateway_name}"
  retention_in_days = var.cloudwatch_log_retention_days
  kms_key_id        = var.enable_encryption ? aws_kms_key.cloudwatch[0].arn : null

  tags = {
    Name        = "groceryoptima-api-gateway-logs-${var.environment}"
    Environment = var.environment
    Service     = "api-gateway"
    Component   = "logs"
  }
}

resource "aws_cloudwatch_log_group" "cognito_logs" {
  count             = var.create_cloudwatch_monitoring && var.create_cognito_user_pool ? 1 : 0
  name              = "/aws/cognito-idp/${aws_cognito_user_pool.main[0].name}"
  retention_in_days = var.cloudwatch_log_retention_days
  kms_key_id        = var.enable_encryption ? aws_kms_key.cloudwatch[0].arn : null

  tags = {
    Name        = "groceryoptima-cognito-logs-${var.environment}"
    Environment = var.environment
    Service     = "cognito"
    Component   = "logs"
  }
}

resource "aws_cloudwatch_log_group" "secrets_manager_logs" {
  count             = var.create_cloudwatch_monitoring && var.create_secrets_manager ? 1 : 0
  name              = "/aws/secretsmanager"
  retention_in_days = var.cloudwatch_log_retention_days
  kms_key_id        = var.enable_encryption ? aws_kms_key.cloudwatch[0].arn : null

  tags = {
    Name        = "groceryoptima-secrets-logs-${var.environment}"
    Environment = var.environment
    Service     = "secrets-manager"
    Component   = "logs"
  }
}

resource "aws_cloudwatch_log_group" "vpc_flow_logs" {
  count             = var.create_cloudwatch_monitoring && var.enable_vpc_flow_logs ? 1 : 0
  name              = "/aws/vpc/flow-logs/${var.vpc_name}"
  retention_in_days = var.cloudwatch_log_retention_days
  kms_key_id        = var.enable_encryption ? aws_kms_key.cloudwatch[0].arn : null

  tags = {
    Name        = "groceryoptima-vpc-flow-logs-${var.environment}"
    Environment = var.environment
    Service     = "vpc"
    Component   = "flow-logs"
  }
}

resource "aws_cloudwatch_log_group" "application_logs" {
  count             = var.create_cloudwatch_monitoring ? 1 : 0
  name              = "/aws/lambda/groceryoptima-application"
  retention_in_days = var.cloudwatch_log_retention_days
  kms_key_id        = var.enable_encryption ? aws_kms_key.cloudwatch[0].arn : null

  tags = {
    Name        = "groceryoptima-application-logs-${var.environment}"
    Environment = var.environment
    Service     = "application"
    Component   = "logs"
  }
}

# KMS Key for CloudWatch Logs encryption
resource "aws_kms_key" "cloudwatch" {
  count                   = var.create_cloudwatch_monitoring && var.enable_encryption ? 1 : 0
  description             = "KMS key for CloudWatch Logs encryption"
  deletion_window_in_days = 30
  enable_key_rotation     = true

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid    = "Enable IAM User Permissions"
        Effect = "Allow"
        Principal = {
          AWS = "arn:aws:iam::${data.aws_caller_identity.current.account_id}:root"
        }
        Action   = "kms:*"
        Resource = "*"
      },
      {
        Sid    = "Allow CloudWatch Logs to use the key"
        Effect = "Allow"
        Principal = {
          Service = "logs.${var.aws_region}.amazonaws.com"
        }
        Action = [
          "kms:Encrypt",
          "kms:Decrypt",
          "kms:ReEncrypt*",
          "kms:GenerateDataKey*",
          "kms:DescribeKey"
        ]
        Resource = "*"
        Condition = {
          ArnEquals = {
            "kms:EncryptionContext:aws:logs:arn" = "arn:aws:logs:${var.aws_region}:${data.aws_caller_identity.current.account_id}:log-group:*"
          }
        }
      }
    ]
  })

  tags = {
    Name = "groceryoptima-cloudwatch-key-${var.environment}"
  }
}

resource "aws_kms_alias" "cloudwatch" {
  count         = var.create_cloudwatch_monitoring && var.enable_encryption ? 1 : 0
  name          = "alias/groceryoptima-cloudwatch-${var.environment}"
  target_key_id = aws_kms_key.cloudwatch[0].key_id
}

# CloudWatch Alarms - Infrastructure Monitoring

# RDS Alarms
resource "aws_cloudwatch_metric_alarm" "rds_cpu_utilization" {
  count               = var.enable_detailed_monitoring && var.create_rds ? 1 : 0
  alarm_name          = "groceryoptima-rds-cpu-${var.environment}"
  comparison_operator = "GreaterThanThreshold"
  evaluation_periods  = "2"
  metric_name         = "CPUUtilization"
  namespace           = "AWS/RDS"
  period              = "300"
  statistic           = "Average"
  threshold           = var.rds_cpu_threshold
  alarm_description   = "RDS CPU utilization is too high"
  alarm_actions       = [aws_sns_topic.monitoring_alerts[0].arn]

  dimensions = {
    DBInstanceIdentifier = aws_db_instance.main[0].identifier
  }

  tags = {
    Name = "groceryoptima-rds-cpu-alarm-${var.environment}"
  }
}

resource "aws_cloudwatch_metric_alarm" "rds_free_storage_space" {
  count               = var.enable_detailed_monitoring && var.create_rds ? 1 : 0
  alarm_name          = "groceryoptima-rds-storage-${var.environment}"
  comparison_operator = "LessThanThreshold"
  evaluation_periods  = "1"
  metric_name         = "FreeStorageSpace"
  namespace           = "AWS/RDS"
  period              = "300"
  statistic           = "Average"
  threshold           = var.rds_free_storage_threshold
  alarm_description   = "RDS free storage space is too low"
  alarm_actions       = [aws_sns_topic.monitoring_alerts[0].arn]

  dimensions = {
    DBInstanceIdentifier = aws_db_instance.main[0].identifier
  }

  tags = {
    Name = "groceryoptima-rds-storage-alarm-${var.environment}"
  }
}

resource "aws_cloudwatch_metric_alarm" "rds_database_connections" {
  count               = var.enable_detailed_monitoring && var.create_rds ? 1 : 0
  alarm_name          = "groceryoptima-rds-connections-${var.environment}"
  comparison_operator = "GreaterThanThreshold"
  evaluation_periods  = "2"
  metric_name         = "DatabaseConnections"
  namespace           = "AWS/RDS"
  period              = "300"
  statistic           = "Average"
  threshold           = var.rds_max_connections * 0.8
  alarm_description   = "RDS database connections are too high"
  alarm_actions       = [aws_sns_topic.monitoring_alerts[0].arn]

  dimensions = {
    DBInstanceIdentifier = aws_db_instance.main[0].identifier
  }

  tags = {
    Name = "groceryoptima-rds-connections-alarm-${var.environment}"
  }
}

# ElastiCache Alarms
resource "aws_cloudwatch_metric_alarm" "redis_cpu_utilization" {
  count               = var.enable_detailed_monitoring && var.create_redis ? 1 : 0
  alarm_name          = "groceryoptima-redis-cpu-${var.environment}"
  comparison_operator = "GreaterThanThreshold"
  evaluation_periods  = "2"
  metric_name         = "CPUUtilization"
  namespace           = "AWS/ElastiCache"
  period              = "300"
  statistic           = "Average"
  threshold           = var.redis_cpu_threshold
  alarm_description   = "Redis CPU utilization is too high"
  alarm_actions       = [aws_sns_topic.monitoring_alerts[0].arn]

  dimensions = {
    CacheClusterId = aws_elasticache_cluster.main[0].cluster_id
  }

  tags = {
    Name = "groceryoptima-redis-cpu-alarm-${var.environment}"
  }
}

resource "aws_cloudwatch_metric_alarm" "redis_memory_utilization" {
  count               = var.enable_detailed_monitoring && var.create_redis ? 1 : 0
  alarm_name          = "groceryoptima-redis-memory-${var.environment}"
  comparison_operator = "GreaterThanThreshold"
  evaluation_periods  = "2"
  metric_name         = "DatabaseMemoryUsagePercentage"
  namespace           = "AWS/ElastiCache"
  period              = "300"
  statistic           = "Average"
  threshold           = var.redis_memory_threshold
  alarm_description   = "Redis memory utilization is too high"
  alarm_actions       = [aws_sns_topic.monitoring_alerts[0].arn]

  dimensions = {
    CacheClusterId = aws_elasticache_cluster.main[0].cluster_id
  }

  tags = {
    Name = "groceryoptima-redis-memory-alarm-${var.environment}"
  }
}

resource "aws_cloudwatch_metric_alarm" "redis_curr_connections" {
  count               = var.enable_detailed_monitoring && var.create_redis ? 1 : 0
  alarm_name          = "groceryoptima-redis-connections-${var.environment}"
  comparison_operator = "GreaterThanThreshold"
  evaluation_periods  = "2"
  metric_name         = "CurrConnections"
  namespace           = "AWS/ElastiCache"
  period              = "300"
  statistic           = "Average"
  threshold           = var.redis_max_connections * 0.8
  alarm_description   = "Redis current connections are too high"
  alarm_actions       = [aws_sns_topic.monitoring_alerts[0].arn]

  dimensions = {
    CacheClusterId = aws_elasticache_cluster.main[0].cluster_id
  }

  tags = {
    Name = "groceryoptima-redis-connections-alarm-${var.environment}"
  }
}

# OpenSearch Alarms
resource "aws_cloudwatch_metric_alarm" "opensearch_cpu_utilization" {
  count               = var.enable_detailed_monitoring && var.create_opensearch ? 1 : 0
  alarm_name          = "groceryoptima-opensearch-cpu-${var.environment}"
  comparison_operator = "GreaterThanThreshold"
  evaluation_periods  = "2"
  metric_name         = "CPUUtilization"
  namespace           = "AWS/OpenSearch"
  period              = "300"
  statistic           = "Average"
  threshold           = var.opensearch_cpu_threshold
  alarm_description   = "OpenSearch CPU utilization is too high"
  alarm_actions       = [aws_sns_topic.monitoring_alerts[0].arn]

  dimensions = {
    DomainName = aws_opensearch_domain.main[0].domain_name
  }

  tags = {
    Name = "groceryoptima-opensearch-cpu-alarm-${var.environment}"
  }
}

resource "aws_cloudwatch_metric_alarm" "opensearch_free_storage_space" {
  count               = var.enable_detailed_monitoring && var.create_opensearch ? 1 : 0
  alarm_name          = "groceryoptima-opensearch-storage-${var.environment}"
  comparison_operator = "LessThanThreshold"
  evaluation_periods  = "1"
  metric_name         = "FreeStorageSpace"
  namespace           = "AWS/OpenSearch"
  period              = "300"
  statistic           = "Average"
  threshold           = var.opensearch_free_storage_threshold
  alarm_description   = "OpenSearch free storage space is too low"
  alarm_actions       = [aws_sns_topic.monitoring_alerts[0].arn]

  dimensions = {
    DomainName = aws_opensearch_domain.main[0].domain_name
  }

  tags = {
    Name = "groceryoptima-opensearch-storage-alarm-${var.environment}"
  }
}

resource "aws_cloudwatch_metric_alarm" "opensearch_cluster_status_red" {
  count               = var.enable_detailed_monitoring && var.create_opensearch ? 1 : 0
  alarm_name          = "groceryoptima-opensearch-status-${var.environment}"
  comparison_operator = "GreaterThanThreshold"
  evaluation_periods  = "1"
  metric_name         = "ClusterStatus.red"
  namespace           = "AWS/OpenSearch"
  period              = "300"
  statistic           = "Maximum"
  threshold           = "0"
  alarm_description   = "OpenSearch cluster status is red"
  alarm_actions       = [aws_sns_topic.monitoring_alerts[0].arn]

  dimensions = {
    DomainName = aws_opensearch_domain.main[0].domain_name
  }

  tags = {
    Name = "groceryoptima-opensearch-status-alarm-${var.environment}"
  }
}

# API Gateway Alarms
resource "aws_cloudwatch_metric_alarm" "api_gateway_5xx_error" {
  count               = var.enable_detailed_monitoring && var.create_api_gateway ? 1 : 0
  alarm_name          = "groceryoptima-api-5xx-${var.environment}"
  comparison_operator = "GreaterThanThreshold"
  evaluation_periods  = "2"
  metric_name         = "5XXError"
  namespace           = "AWS/ApiGateway"
  period              = "300"
  statistic           = "Sum"
  threshold           = var.api_5xx_threshold
  alarm_description   = "API Gateway 5XX errors are too high"
  alarm_actions       = [aws_sns_topic.monitoring_alerts[0].arn]

  dimensions = {
    ApiName = var.api_gateway_name
  }

  tags = {
    Name = "groceryoptima-api-5xx-alarm-${var.environment}"
  }
}

resource "aws_cloudwatch_metric_alarm" "api_gateway_latency" {
  count               = var.enable_detailed_monitoring && var.create_api_gateway ? 1 : 0
  alarm_name          = "groceryoptima-api-latency-${var.environment}"
  comparison_operator = "GreaterThanThreshold"
  evaluation_periods  = "2"
  metric_name         = "Latency"
  namespace           = "AWS/ApiGateway"
  period              = "300"
  statistic           = "Average"
  threshold           = var.api_latency_threshold
  alarm_description   = "API Gateway latency is too high"
  alarm_actions       = [aws_sns_topic.monitoring_alerts[0].arn]

  dimensions = {
    ApiName = var.api_gateway_name
  }

  tags = {
    Name = "groceryoptima-api-latency-alarm-${var.environment}"
  }
}

# CloudWatch Dashboard
resource "aws_cloudwatch_dashboard" "main" {
  count          = var.create_cloudwatch_monitoring && var.create_cloudwatch_dashboard ? 1 : 0
  dashboard_name = "groceryoptima-dashboard-${var.environment}"

  dashboard_body = jsonencode({
    widgets = [
      # Overview Metrics
      {
        type   = "metric"
        x      = 0
        y      = 0
        width  = 12
        height = 6

        properties = {
          metrics = [
            ["AWS/RDS", "CPUUtilization", "DBInstanceIdentifier", aws_db_instance.main[0].identifier],
            [".", "DatabaseConnections", ".", "."],
            ["AWS/ElastiCache", "CPUUtilization", "CacheClusterId", aws_elasticache_cluster.main[0].cluster_id],
            [".", "CurrConnections", ".", "."]
          ]
          view    = "timeSeries"
          stacked = false
          region  = var.aws_region
          title   = "Infrastructure Overview"
          period  = 300
        }
      },
      # RDS Details
      {
        type   = "metric"
        x      = 0
        y      = 6
        width  = 6
        height = 6

        properties = {
          metrics = [
            ["AWS/RDS", "CPUUtilization", "DBInstanceIdentifier", aws_db_instance.main[0].identifier],
            [".", "FreeStorageSpace", ".", "."],
            [".", "DatabaseConnections", ".", "."],
            [".", "ReadIOPS", ".", "."],
            [".", "WriteIOPS", ".", "."]
          ]
          view    = "timeSeries"
          stacked = false
          region  = var.aws_region
          title   = "RDS Performance Metrics"
          period  = 300
        }
      },
      # Redis Details
      {
        type   = "metric"
        x      = 6
        y      = 6
        width  = 6
        height = 6

        properties = {
          metrics = [
            ["AWS/ElastiCache", "CPUUtilization", "CacheClusterId", aws_elasticache_cluster.main[0].cluster_id],
            [".", "DatabaseMemoryUsagePercentage", ".", "."],
            [".", "CurrConnections", ".", "."],
            [".", "GetHits", ".", "."],
            [".", "GetMisses", ".", "."]
          ]
          view    = "timeSeries"
          stacked = false
          region  = var.aws_region
          title   = "Redis Performance Metrics"
          period  = 300
        }
      },
      # OpenSearch Details
      {
        type   = "metric"
        x      = 0
        y      = 12
        width  = 6
        height = 6

        properties = {
          metrics = [
            ["AWS/OpenSearch", "CPUUtilization", "DomainName", aws_opensearch_domain.main[0].domain_name],
            [".", "FreeStorageSpace", ".", "."],
            [".", "SearchRate", ".", "."],
            [".", "IndexRate", ".", "."],
            [".", "ClusterStatus.green", ".", "."],
            [".", "ClusterStatus.yellow", ".", "."],
            [".", "ClusterStatus.red", ".", "."]
          ]
          view    = "timeSeries"
          stacked = false
          region  = var.aws_region
          title   = "OpenSearch Performance Metrics"
          period  = 300
        }
      },
      # API Gateway Details
      {
        type   = "metric"
        x      = 6
        y      = 12
        width  = 6
        height = 6

        properties = {
          metrics = [
            ["AWS/ApiGateway", "Count", "ApiName", var.api_gateway_name],
            [".", "4XXError", ".", "."],
            [".", "5XXError", ".", "."],
            [".", "Latency", ".", "."],
            [".", "DataProcessed", ".", "."]
          ]
          view    = "timeSeries"
          stacked = false
          region  = var.aws_region
          title   = "API Gateway Performance Metrics"
          period  = 300
        }
      },
      # EKS Details (if enabled)
      var.create_eks_cluster ? {
        type   = "metric"
        x      = 0
        y      = 18
        width  = 12
        height = 6

        properties = {
          metrics = [
            ["AWS/EKS", "ClusterFailedNodeCount", "ClusterName", var.eks_cluster_name],
            [".", "NodeCount", ".", "."],
            ["AWS/EC2", "CPUUtilization", "ClusterName", var.eks_cluster_name],
            [".", "NetworkIn", ".", "."],
            [".", "NetworkOut", ".", "."]
          ]
          view    = "timeSeries"
          stacked = false
          region  = var.aws_region
          title   = "EKS Cluster Metrics"
          period  = 300
        }
      } : null,
      # Authentication Metrics (if enabled)
      var.create_cognito_user_pool ? {
        type   = "metric"
        x      = 0
        y      = 24
        width  = 6
        height = 6

        properties = {
          metrics = [
            ["AWS/Cognito", "SignInSuccesses", "UserPool", aws_cognito_user_pool.main[0].name],
            [".", "SignInFailures", ".", "."],
            [".", "SignUpSuccesses", ".", "."],
            [".", "SignUpFailures", ".", "."]
          ]
          view    = "timeSeries"
          stacked = false
          region  = var.aws_region
          title   = "Authentication Metrics"
          period  = 300
        }
      } : null,
      # Secrets Manager Metrics (if enabled)
      var.create_secrets_manager ? {
        type   = "metric"
        x      = 6
        y      = 24
        width  = 6
        height = 6

        properties = {
          metrics = [
            ["AWS/SecretsManager", "AccessDenied", "SecretId", aws_secretsmanager_secret.api_keys[0].name],
            [".", "RotationFailed", ".", "."],
            ["AWS/SecretsManager", "AccessDenied", "SecretId", aws_secretsmanager_secret.database_credentials[0].name],
            ["AWS/SecretsManager", "AccessDenied", "SecretId", aws_secretsmanager_secret.agent_configurations[0].name]
          ]
          view    = "timeSeries"
          stacked = false
          region  = var.aws_region
          title   = "Secrets Manager Metrics"
          period  = 300
        }
      } : null
    ]
  })
}

# SNS Topic for Monitoring Alerts
resource "aws_sns_topic" "monitoring_alerts" {
  count = var.create_cloudwatch_monitoring ? 1 : 0
  name  = "groceryoptima-monitoring-alerts-${var.environment}"

  tags = {
    Name = "groceryoptima-monitoring-alerts-${var.environment}"
  }
}

# SNS Topic Subscription (Email)
resource "aws_sns_topic_subscription" "monitoring_alerts_email" {
  count     = var.create_cloudwatch_monitoring && var.alarm_email != "" ? 1 : 0
  topic_arn = aws_sns_topic.monitoring_alerts[0].arn
  protocol  = "email"
  endpoint  = var.alarm_email
}

# CloudWatch Events/EventBridge Rules

# RDS Event Subscription
resource "aws_db_event_subscription" "rds_events" {
  count     = var.create_cloudwatch_monitoring && var.create_rds && var.enable_rds_event_subscription ? 1 : 0
  name      = "groceryoptima-rds-events-${var.environment}"
  sns_topic = aws_sns_topic.monitoring_alerts[0].arn

  source_type = "db-instance"
  source_ids  = [aws_db_instance.main[0].id]

  event_categories = [
    "availability",
    "backup",
    "configuration",
    "deletion",
    "failure",
    "maintenance",
    "notification",
    "recovery",
    "restoration"
  ]

  tags = {
    Name = "groceryoptima-rds-events-${var.environment}"
  }
}

# CloudWatch Event Rule for RDS Maintenance
resource "aws_cloudwatch_event_rule" "rds_maintenance" {
  count       = var.create_cloudwatch_monitoring && var.create_rds ? 1 : 0
  name        = "groceryoptima-rds-maintenance-${var.environment}"
  description = "Capture RDS maintenance events"

  event_pattern = jsonencode({
    source = ["aws.rds"]
    detail-type = ["RDS DB Instance Event"]
    detail = {
      EventCategories = ["maintenance"]
      SourceIdentifier = [aws_db_instance.main[0].identifier]
    }
  })

  tags = {
    Name = "groceryoptima-rds-maintenance-rule-${var.environment}"
  }
}

resource "aws_cloudwatch_event_target" "rds_maintenance" {
  count     = var.create_cloudwatch_monitoring && var.create_rds ? 1 : 0
  rule      = aws_cloudwatch_event_rule.rds_maintenance[0].name
  arn       = aws_sns_topic.monitoring_alerts[0].arn
}

# CloudWatch Event Rule for Security Events
resource "aws_cloudwatch_event_rule" "security_events" {
  count       = var.create_cloudwatch_monitoring ? 1 : 0
  name        = "groceryoptima-security-events-${var.environment}"
  description = "Capture security-related events"

  event_pattern = jsonencode({
    source = [
      "aws.iam",
      "aws.cloudtrail",
      "aws.guardduty",
      "aws.securityhub"
    ]
    detail-type = [
      "AWS API Call via CloudTrail",
      "AWS Console Sign In via CloudTrail"
    ]
  })

  tags = {
    Name = "groceryoptima-security-events-rule-${var.environment}"
  }
}

resource "aws_cloudwatch_event_target" "security_events" {
  count     = var.create_cloudwatch_monitoring ? 1 : 0
  rule      = aws_cloudwatch_event_rule.security_events[0].name
  arn       = aws_sns_topic.monitoring_alerts[0].arn
}

# X-Ray Configuration (if enabled)
resource "aws_xray_sampling_rule" "main" {
  count       = var.create_cloudwatch_monitoring && var.enable_xray ? 1 : 0
  name        = "groceryoptima-sampling-${var.environment}"
  description = "X-Ray sampling rule for GroceryOptima"

  priority    = 100
  version     = 1
  reservoir_size = 100
  fixed_rate     = 0.1

  service_name = "*"
  service_type = "*"
  host         = "*"
  http_method  = "*"
  url_path     = "/api/*"
  resource_arn = "*"

  attributes = {
    service_name = "groceryoptima"
    environment  = var.environment
  }

  tags = {
    Name = "groceryoptima-xray-sampling-${var.environment}"
  }
}

# CloudWatch Composite Alarm for Overall Health
resource "aws_cloudwatch_composite_alarm" "overall_health" {
  count             = var.create_cloudwatch_monitoring && var.create_composite_alarm ? 1 : 0
  alarm_name        = "groceryoptima-overall-health-${var.environment}"
  alarm_description = "Composite alarm for overall system health"

  alarm_rule = join(" OR ", [
    var.create_rds ? "ALARM(\"${aws_cloudwatch_metric_alarm.rds_cpu_utilization[0].alarm_name}\")" : "",
    var.create_redis ? "ALARM(\"${aws_cloudwatch_metric_alarm.redis_cpu_utilization[0].alarm_name}\")" : "",
    var.create_opensearch ? "ALARM(\"${aws_cloudwatch_metric_alarm.opensearch_cpu_utilization[0].alarm_name}\")" : "",
    var.create_api_gateway ? "ALARM(\"${aws_cloudwatch_metric_alarm.api_gateway_5xx_error[0].alarm_name}\")" : "",
    var.create_cognito_user_pool && var.enable_cognito_advanced_security ? "ALARM(\"${aws_cloudwatch_metric_alarm.cognito_compromised_credentials[0].alarm_name}\")" : "",
    var.create_eks_cluster ? "ALARM(\"${aws_cloudwatch_metric_alarm.eks_cluster_failed_nodes[0].alarm_name}\")" : ""
  ])

  alarm_actions = [aws_sns_topic.monitoring_alerts[0].arn]

  tags = {
    Name = "groceryoptima-overall-health-alarm-${var.environment}"
  }
}
