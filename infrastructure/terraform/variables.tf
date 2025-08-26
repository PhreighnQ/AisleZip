# Variables for GroceryOptima High-Level Architecture
# AWS Bedrock AgentCore Infrastructure Configuration

variable "aws_region" {
  description = "AWS region for deploying resources"
  type        = string
  default     = "us-east-1"

  validation {
    condition = contains([
      "us-east-1", "us-east-2", "us-west-2", "eu-west-1",
      "eu-central-1", "ap-southeast-1", "ap-southeast-2"
    ], var.aws_region)
    error_message = "AWS region must be one of the supported regions for Bedrock AgentCore."
  }
}

variable "environment" {
  description = "Environment name (dev, staging, prod)"
  type        = string
  default     = "dev"

  validation {
    condition     = contains(["dev", "staging", "prod"], var.environment)
    error_message = "Environment must be one of: dev, staging, prod."
  }
}

variable "project_name" {
  description = "Name of the project"
  type        = string
  default     = "GroceryOptima"
}

variable "create_terraform_state_bucket" {
  description = "Whether to create S3 bucket for Terraform state (set to false if using existing bucket)"
  type        = bool
  default     = true
}

variable "agent_artifacts_bucket_versioning" {
  description = "Enable versioning for agent artifacts S3 bucket"
  type        = bool
  default     = true
}

variable "bedrock_log_retention_days" {
  description = "Retention period for Bedrock CloudWatch logs in days"
  type        = number
  default     = 30

  validation {
    condition     = contains([7, 14, 30, 60, 90, 120, 150, 180, 365, 400, 545, 731, 1827, 3653], var.bedrock_log_retention_days)
    error_message = "Log retention must be one of the valid CloudWatch retention values."
  }
}

# IAM Configuration Variables
variable "engineering_department_tag" {
  description = "Department tag value for engineering team IAM policies"
  type        = string
  default     = "Engineering"
}

variable "additional_iam_tags" {
  description = "Additional tags to apply to IAM resources"
  type        = map(string)
  default     = {}
}

# Agent Configuration Variables
variable "max_agents_per_environment" {
  description = "Maximum number of agents that can be deployed per environment"
  type        = number
  default     = 10

  validation {
    condition     = var.max_agents_per_environment > 0 && var.max_agents_per_environment <= 50
    error_message = "Max agents per environment must be between 1 and 50."
  }
}

variable "agent_timeout_seconds" {
  description = "Default timeout for agent operations in seconds"
  type        = number
  default     = 300

  validation {
    condition     = var.agent_timeout_seconds >= 30 && var.agent_timeout_seconds <= 900
    error_message = "Agent timeout must be between 30 and 900 seconds."
  }
}

# Resource Naming Variables
variable "resource_name_prefix" {
  description = "Prefix for all resource names"
  type        = string
  default     = "groceryoptima"
}

variable "use_custom_domain" {
  description = "Whether to use custom domain for API Gateway"
  type        = bool
  default     = false
}

variable "custom_domain_name" {
  description = "Custom domain name for API Gateway (required if use_custom_domain is true)"
  type        = string
  default     = ""

  validation {
    condition     = var.use_custom_domain ? length(var.custom_domain_name) > 0 : true
    error_message = "Custom domain name is required when use_custom_domain is true."
  }
}

# Cost Optimization Variables
variable "enable_cost_optimization" {
  description = "Enable cost optimization features like auto-shutdown"
  type        = bool
  default     = true
}

variable "non_prod_auto_shutdown" {
  description = "Auto-shutdown schedule for non-production environments (cron expression)"
  type        = string
  default     = "cron(0 2 ? * SUN *)" # Every Sunday at 2 AM
}

# Security Variables
variable "enable_encryption" {
  description = "Enable encryption for all applicable resources"
  type        = bool
  default     = true
}

variable "enable_backup" {
  description = "Enable automated backups for stateful resources"
  type        = bool
  default     = true
}

variable "backup_retention_days" {
  description = "Retention period for automated backups in days"
  type        = number
  default     = 30

  validation {
    condition     = var.backup_retention_days >= 1 && var.backup_retention_days <= 365
    error_message = "Backup retention must be between 1 and 365 days."
  }
}

# Monitoring Variables
variable "enable_detailed_monitoring" {
  description = "Enable detailed CloudWatch monitoring for all resources"
  type        = bool
  default     = true
}

variable "alarm_email" {
  description = "Email address for CloudWatch alarm notifications"
  type        = string
  default     = ""

  validation {
    condition     = can(regex("^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\\.[a-zA-Z]{2,}$", var.alarm_email)) || var.alarm_email == ""
    error_message = "Alarm email must be a valid email address."
  }
}

# Network Configuration
variable "vpc_cidr" {
  description = "CIDR block for VPC"
  type        = string
  default     = "10.0.0.0/16"

  validation {
    condition     = can(cidrnetmask(var.vpc_cidr))
    error_message = "VPC CIDR must be a valid CIDR block."
  }
}

variable "availability_zones" {
  description = "List of availability zones to use"
  type        = list(string)
  default     = []

  validation {
    condition = length(var.availability_zones) == 0 || length(var.availability_zones) >= 2
    error_message = "Must specify either no availability zones (auto-select) or at least 2 for high availability."
  }
}

# Database Configuration
variable "db_instance_class" {
  description = "RDS instance class for PostgreSQL database"
  type        = string
  default     = "db.t3.micro"

  validation {
    condition = can(regex("^db\\.", var.db_instance_class))
    error_message = "DB instance class must be a valid RDS instance type."
  }
}

variable "db_allocated_storage" {
  description = "Allocated storage for RDS database in GB"
  type        = number
  default     = 20

  validation {
    condition     = var.db_allocated_storage >= 20 && var.db_allocated_storage <= 65536
    error_message = "DB allocated storage must be between 20 and 65536 GB."
  }
}

# Cache Configuration
variable "redis_node_type" {
  description = "ElastiCache Redis node type"
  type        = string
  default     = "cache.t3.micro"

  validation {
    condition = can(regex("^cache\\.", var.redis_node_type))
    error_message = "Redis node type must be a valid ElastiCache instance type."
  }
}

variable "redis_num_cache_nodes" {
  description = "Number of cache nodes in Redis cluster"
  type        = number
  default     = 1

  validation {
    condition     = var.redis_num_cache_nodes >= 1 && var.redis_num_cache_nodes <= 6
    error_message = "Redis cache nodes must be between 1 and 6."
  }
}

# Search Configuration
variable "opensearch_instance_type" {
  description = "OpenSearch instance type"
  type        = string
  default     = "t3.small.search"

  validation {
    condition = can(regex("\\.search$", var.opensearch_instance_type))
    error_message = "OpenSearch instance type must be a valid OpenSearch instance type."
  }
}

variable "opensearch_instance_count" {
  description = "Number of OpenSearch instances"
  type        = number
  default     = 1

  validation {
    condition     = var.opensearch_instance_count >= 1 && var.opensearch_instance_count <= 10
    error_message = "OpenSearch instance count must be between 1 and 10."
  }
}

variable "opensearch_ebs_volume_size" {
  description = "EBS volume size for OpenSearch in GB"
  type        = number
  default     = 20

  validation {
    condition     = var.opensearch_ebs_volume_size >= 10 && var.opensearch_ebs_volume_size <= 1000
    error_message = "OpenSearch EBS volume size must be between 10 and 1000 GB."
  }
}

# VPC and Networking Variables
variable "enable_nat_gateway" {
  description = "Enable NAT Gateway for private subnets to access internet"
  type        = bool
  default     = true
}

variable "enable_vpc_endpoints" {
  description = "Enable VPC endpoints for AWS services"
  type        = bool
  default     = true
}

variable "single_nat_gateway" {
  description = "Use a single NAT Gateway for all private subnets (cheaper but less resilient)"
  type        = bool
  default     = false
}

# Subnet Configuration
variable "public_subnet_suffix" {
  description = "Suffix for public subnet naming"
  type        = string
  default     = "public"
}

variable "private_subnet_suffix" {
  description = "Suffix for private subnet naming"
  type        = string
  default     = "private"
}

variable "database_subnet_suffix" {
  description = "Suffix for database subnet naming"
  type        = string
  default     = "database"
}

variable "elasticache_subnet_suffix" {
  description = "Suffix for elasticache subnet naming"
  type        = string
  default     = "elasticache"
}

# Security Group Configuration
variable "security_group_name_prefix" {
  description = "Prefix for security group names"
  type        = string
  default     = "groceryoptima"
}

# Database Subnet Group
variable "create_database_subnet_group" {
  description = "Create database subnet group"
  type        = bool
  default     = true
}

variable "database_subnet_group_name" {
  description = "Name for database subnet group"
  type        = string
  default     = "groceryoptima-database"
}

# ElastiCache Subnet Group
variable "create_elasticache_subnet_group" {
  description = "Create ElastiCache subnet group"
  type        = bool
  default     = true
}

variable "elasticache_subnet_group_name" {
  description = "Name for ElastiCache subnet group"
  type        = string
  default     = "groceryoptima-elasticache"
}

# EKS Configuration
variable "eks_cluster_name" {
  description = "Name of the EKS cluster"
  type        = string
  default     = "groceryoptima"
}

variable "eks_cluster_version" {
  description = "Kubernetes version for EKS cluster"
  type        = string
  default     = "1.28"
}

variable "eks_node_instance_types" {
  description = "Instance types for EKS worker nodes"
  type        = list(string)
  default     = ["t3.medium", "t3.large"]
}

variable "eks_node_desired_capacity" {
  description = "Desired number of worker nodes"
  type        = number
  default     = 3

  validation {
    condition     = var.eks_node_desired_capacity >= 1 && var.eks_node_desired_capacity <= 50
    error_message = "EKS node desired capacity must be between 1 and 50."
  }
}

variable "eks_node_min_size" {
  description = "Minimum number of worker nodes"
  type        = number
  default     = 2

  validation {
    condition     = var.eks_node_min_size >= 1
    error_message = "EKS node minimum size must be at least 1."
  }
}

variable "eks_node_max_size" {
  description = "Maximum number of worker nodes"
  type        = number
  default     = 10

  validation {
    condition     = var.eks_node_max_size >= var.eks_node_desired_capacity
    error_message = "EKS node maximum size must be greater than or equal to desired capacity."
  }
}

# Load Balancer Configuration
variable "create_application_load_balancer" {
  description = "Create Application Load Balancer"
  type        = bool
  default     = true
}

variable "alb_name" {
  description = "Name for Application Load Balancer"
  type        = string
  default     = "groceryoptima-alb"
}

variable "alb_enable_deletion_protection" {
  description = "Enable deletion protection for ALB"
  type        = bool
  default     = true
}

# Network ACLs
variable "create_network_acls" {
  description = "Create network ACLs for additional security"
  type        = bool
  default     = true
}

variable "network_acl_name_prefix" {
  description = "Prefix for network ACL names"
  type        = string
  default     = "groceryoptima-nacl"
}

# Flow Logs
variable "enable_vpc_flow_logs" {
  description = "Enable VPC flow logs for network monitoring"
  type        = bool
  default     = true
}

variable "vpc_flow_logs_retention_days" {
  description = "Retention period for VPC flow logs in days"
  type        = number
  default     = 30

  validation {
    condition     = contains([7, 14, 30, 60, 90, 120, 150, 180, 365, 400, 545, 731, 1827, 3653], var.vpc_flow_logs_retention_days)
    error_message = "Flow logs retention must be one of the valid CloudWatch retention values."
  }
}

# Route 53 Configuration
variable "create_route53_zone" {
  description = "Create Route 53 hosted zone"
  type        = bool
  default     = false
}

variable "domain_name" {
  description = "Domain name for Route 53 hosted zone"
  type        = string
  default     = "groceryoptima.local"
}

# WAF Configuration
variable "create_waf" {
  description = "Create Web Application Firewall"
  type        = bool
  default     = true
}

variable "waf_name" {
  description = "Name for WAF Web ACL"
  type        = string
  default     = "groceryoptima-waf"
}

# Certificate Manager
variable "create_acm_certificate" {
  description = "Create ACM certificate for HTTPS"
  type        = bool
  default     = false
}

variable "certificate_domain_name" {
  description = "Domain name for ACM certificate"
  type        = string
  default     = "*.groceryoptima.com"
}

# VPN Configuration
variable "create_vpn_gateway" {
  description = "Create VPN Gateway for secure access"
  type        = bool
  default     = false
}

variable "vpn_gateway_name" {
  description = "Name for VPN Gateway"
  type        = string
  default     = "groceryoptima-vpn"
}

# RDS Configuration Variables
variable "db_max_allocated_storage" {
  description = "Maximum allocated storage for RDS database in GB"
  type        = number
  default     = 100

  validation {
    condition     = var.db_max_allocated_storage >= var.db_allocated_storage
    error_message = "Max allocated storage must be greater than or equal to allocated storage."
  }
}

variable "db_engine_version" {
  description = "PostgreSQL engine version"
  type        = string
  default     = "15.4"

  validation {
    condition = can(regex("^15\\.", var.db_engine_version))
    error_message = "DB engine version must be PostgreSQL 15.x."
  }
}

variable "db_port" {
  description = "Port for PostgreSQL database"
  type        = number
  default     = 5432

  validation {
    condition     = var.db_port > 1024 && var.db_port < 65536
    error_message = "DB port must be between 1025 and 65535."
  }
}

variable "db_username" {
  description = "Username for PostgreSQL database"
  type        = string
  default     = "groceryoptima_admin"

  validation {
    condition     = can(regex("^[a-zA-Z][a-zA-Z0-9_]*$", var.db_username))
    error_message = "DB username must start with a letter and contain only alphanumeric characters and underscores."
  }
}

variable "db_name" {
  description = "Name of the PostgreSQL database"
  type        = string
  default     = "groceryoptima"

  validation {
    condition     = can(regex("^[a-zA-Z][a-zA-Z0-9_]*$", var.db_name))
    error_message = "DB name must start with a letter and contain only alphanumeric characters and underscores."
  }
}

variable "db_maintenance_window" {
  description = "Maintenance window for RDS database"
  type        = string
  default     = "sun:03:00-sun:04:00"
}

variable "db_backup_window" {
  description = "Backup window for RDS database"
  type        = string
  default     = "02:00-03:00"
}

variable "db_performance_insights_retention" {
  description = "Retention period for Performance Insights in days"
  type        = number
  default     = 7

  validation {
    condition     = contains([7, 14, 31, 62, 93, 124, 155, 186, 216, 247, 278, 309, 340, 371], var.db_performance_insights_retention)
    error_message = "Performance Insights retention must be one of the valid values."
  }
}

variable "db_monitoring_interval" {
  description = "Enhanced monitoring interval in seconds"
  type        = number
  default     = 60

  validation {
    condition     = contains([0, 1, 5, 10, 15, 30, 60], var.db_monitoring_interval)
    error_message = "Monitoring interval must be 0, 1, 5, 10, 15, 30, or 60 seconds."
  }
}

variable "db_apply_immediately" {
  description = "Apply changes immediately (not recommended for production)"
  type        = bool
  default     = false
}

variable "db_deletion_protection" {
  description = "Enable deletion protection for RDS database"
  type        = bool
  default     = true
}

variable "db_skip_final_snapshot" {
  description = "Skip final snapshot when deleting RDS database"
  type        = bool
  default     = false
}

variable "db_final_snapshot_identifier" {
  description = "Final snapshot identifier for RDS database"
  type        = string
  default     = ""
}

# CloudWatch Alarm Variables
variable "rds_cpu_threshold" {
  description = "CPU utilization threshold for RDS alarm (percentage)"
  type        = number
  default     = 80

  validation {
    condition     = var.rds_cpu_threshold > 0 && var.rds_cpu_threshold <= 100
    error_message = "RDS CPU threshold must be between 1 and 100."
  }
}

variable "rds_storage_threshold_bytes" {
  description = "Free storage space threshold for RDS alarm (bytes)"
  type        = number
  default     = 2000000000 # 2GB

  validation {
    condition     = var.rds_storage_threshold_bytes > 0
    error_message = "RDS storage threshold must be greater than 0."
  }
}

variable "rds_connection_threshold" {
  description = "Database connections threshold for RDS alarm"
  type        = number
  default     = 80

  validation {
    condition     = var.rds_connection_threshold > 0
    error_message = "RDS connection threshold must be greater than 0."
  }
}

variable "rds_alarm_evaluation_periods" {
  description = "Number of evaluation periods for RDS alarms"
  type        = number
  default     = 2

  validation {
    condition     = var.rds_alarm_evaluation_periods > 0
    error_message = "RDS alarm evaluation periods must be greater than 0."
  }
}

variable "rds_alarm_period" {
  description = "Period for RDS alarm evaluation in seconds"
  type        = number
  default     = 300

  validation {
    condition     = var.rds_alarm_period >= 60
    error_message = "RDS alarm period must be at least 60 seconds."
  }
}

# Redis Configuration Variables
variable "redis_engine_version" {
  description = "Redis engine version"
  type        = string
  default     = "7.0"

  validation {
    condition = can(regex("^7\\.", var.redis_engine_version))
    error_message = "Redis engine version must be 7.x."
  }
}

variable "redis_transit_encryption_enabled" {
  description = "Enable TLS/SSL encryption for Redis in transit"
  type        = bool
  default     = true
}

variable "redis_snapshot_retention_limit" {
  description = "Number of days to retain Redis snapshots"
  type        = number
  default     = 7

  validation {
    condition     = var.redis_snapshot_retention_limit >= 0 && var.redis_snapshot_retention_limit <= 35
    error_message = "Redis snapshot retention must be between 0 and 35 days."
  }
}

variable "redis_maintenance_window" {
  description = "Maintenance window for Redis cluster"
  type        = string
  default     = "sun:05:00-sun:06:00"
}

variable "redis_snapshot_window" {
  description = "Snapshot window for Redis cluster"
  type        = string
  default     = "03:00-04:00"
}

variable "redis_apply_immediately" {
  description = "Apply Redis changes immediately (not recommended for production)"
  type        = bool
  default     = false
}

# Redis Alarm Variables
variable "redis_cpu_threshold" {
  description = "CPU utilization threshold for Redis alarm (percentage)"
  type        = number
  default     = 80

  validation {
    condition     = var.redis_cpu_threshold > 0 && var.redis_cpu_threshold <= 100
    error_message = "Redis CPU threshold must be between 1 and 100."
  }
}

variable "redis_memory_threshold" {
  description = "Memory usage threshold for Redis alarm (percentage)"
  type        = number
  default     = 80

  validation {
    condition     = var.redis_memory_threshold > 0 && var.redis_memory_threshold <= 100
    error_message = "Redis memory threshold must be between 1 and 100."
  }
}

variable "redis_connection_threshold" {
  description = "Connection count threshold for Redis alarm"
  type        = number
  default     = 50000

  validation {
    condition     = var.redis_connection_threshold > 0
    error_message = "Redis connection threshold must be greater than 0."
  }
}

variable "redis_alarm_evaluation_periods" {
  description = "Number of evaluation periods for Redis alarms"
  type        = number
  default     = 2

  validation {
    condition     = var.redis_alarm_evaluation_periods > 0
    error_message = "Redis alarm evaluation periods must be greater than 0."
  }
}

variable "redis_alarm_period" {
  description = "Period for Redis alarm evaluation in seconds"
  type        = number
  default     = 300

  validation {
    condition     = var.redis_alarm_period >= 60
    error_message = "Redis alarm period must be at least 60 seconds."
  }
}

# API Gateway Configuration Variables
variable "create_api_gateway" {
  description = "Create REST API Gateway"
  type        = bool
  default     = true
}

variable "create_websocket_api" {
  description = "Create WebSocket API Gateway"
  type        = bool
  default     = true
}

variable "create_vpc_link" {
  description = "Create VPC Link for private integration"
  type        = bool
  default     = false
}

variable "create_cognito_authorizer" {
  description = "Create Cognito User Pool authorizer"
  type        = bool
  default     = false
}

variable "api_integration_uri" {
  description = "URI for API Gateway HTTP integration"
  type        = string
  default     = "https://httpbin.org/post" # Placeholder URI
}

variable "websocket_integration_uri" {
  description = "URI for WebSocket API Gateway integration"
  type        = string
  default     = "https://httpbin.org/post" # Placeholder URI
}

variable "api_allowed_cidr_blocks" {
  description = "CIDR blocks allowed to access API Gateway"
  type        = list(string)
  default     = ["0.0.0.0/0"] # Allow all (restrict in production)
}

variable "api_log_retention_days" {
  description = "Retention period for API Gateway CloudWatch logs in days"
  type        = number
  default     = 30

  validation {
    condition     = contains([1, 3, 5, 7, 14, 30, 60, 90, 120, 150, 180, 365, 400, 545, 731, 1827, 3653], var.api_log_retention_days)
    error_message = "Log retention must be one of the valid CloudWatch retention values."
  }
}

variable "api_throttle_burst_limit" {
  description = "API Gateway throttle burst limit"
  type        = number
  default     = 5000

  validation {
    condition     = var.api_throttle_burst_limit > 0
    error_message = "Throttle burst limit must be greater than 0."
  }
}

variable "api_throttle_rate_limit" {
  description = "API Gateway throttle rate limit (requests per second)"
  type        = number
  default     = 1000

  validation {
    condition     = var.api_throttle_rate_limit > 0
    error_message = "Throttle rate limit must be greater than 0."
  }
}

variable "api_quota_limit" {
  description = "API Gateway quota limit"
  type        = number
  default     = 1000000

  validation {
    condition     = var.api_quota_limit > 0
    error_message = "Quota limit must be greater than 0."
  }
}

variable "api_quota_period" {
  description = "API Gateway quota period"
  type        = string
  default     = "MONTH"

  validation {
    condition     = contains(["DAY", "WEEK", "MONTH"], var.api_quota_period)
    error_message = "Quota period must be DAY, WEEK, or MONTH."
  }
}

variable "api_quota_offset" {
  description = "API Gateway quota offset in seconds"
  type        = number
  default     = 0
}

variable "create_api_key" {
  description = "Create API Gateway API key"
  type        = bool
  default     = false
}

# API Gateway Alarm Variables
variable "api_5xx_error_threshold" {
  description = "5XX error count threshold for API Gateway alarm"
  type        = number
  default     = 10

  validation {
    condition     = var.api_5xx_error_threshold > 0
    error_message = "5XX error threshold must be greater than 0."
  }
}

variable "api_latency_threshold" {
  description = "Latency threshold for API Gateway alarm in milliseconds"
  type        = number
  default     = 5000

  validation {
    condition     = var.api_latency_threshold > 0
    error_message = "Latency threshold must be greater than 0."
  }
}

variable "api_alarm_evaluation_periods" {
  description = "Number of evaluation periods for API Gateway alarms"
  type        = number
  default     = 2

  validation {
    condition     = var.api_alarm_evaluation_periods > 0
    error_message = "API alarm evaluation periods must be greater than 0."
  }
}

variable "api_alarm_period" {
  description = "Period for API Gateway alarm evaluation in seconds"
  type        = number
  default     = 300

  validation {
    condition     = var.api_alarm_period >= 60
    error_message = "API alarm period must be at least 60 seconds."
  }
}

# EKS Configuration Variables
variable "create_eks_cluster" {
  description = "Create EKS Kubernetes cluster"
  type        = bool
  default     = true
}

variable "enable_eks_addons" {
  description = "Enable EKS managed add-ons"
  type        = bool
  default     = true
}

variable "enable_ebs_csi_driver" {
  description = "Enable EBS CSI driver for persistent storage"
  type        = bool
  default     = true
}

variable "enable_xray" {
  description = "Enable AWS X-Ray integration for EKS"
  type        = bool
  default     = false
}

variable "eks_endpoint_public_access" {
  description = "Enable public access to EKS cluster endpoint"
  type        = bool
  default     = false
}

variable "eks_public_access_cidrs" {
  description = "CIDR blocks allowed for public access to EKS endpoint"
  type        = list(string)
  default     = []
}

variable "eks_service_ipv4_cidr" {
  description = "IPv4 CIDR block for Kubernetes services"
  type        = string
  default     = "10.100.0.0/16"
}

variable "eks_ip_family" {
  description = "IP family for EKS cluster (ipv4 or ipv6)"
  type        = string
  default     = "ipv4"

  validation {
    condition     = contains(["ipv4", "ipv6"], var.eks_ip_family)
    error_message = "IP family must be ipv4 or ipv6."
  }
}

variable "eks_enabled_cluster_log_types" {
  description = "List of cluster log types to enable for EKS"
  type        = list(string)
  default     = ["api", "audit", "authenticator", "controllerManager", "scheduler"]
}

variable "eks_capacity_type" {
  description = "Capacity type for EKS node group (ON_DEMAND or SPOT)"
  type        = string
  default     = "ON_DEMAND"

  validation {
    condition     = contains(["ON_DEMAND", "SPOT"], var.eks_capacity_type)
    error_message = "Capacity type must be ON_DEMAND or SPOT."
  }
}

variable "eks_max_unavailable" {
  description = "Maximum number of nodes that can be unavailable during node group updates"
  type        = number
  default     = 1

  validation {
    condition     = var.eks_max_unavailable >= 0
    error_message = "Max unavailable must be non-negative."
  }
}

variable "eks_ssh_key_name" {
  description = "SSH key pair name for EKS node access"
  type        = string
  default     = ""
}

variable "eks_ami_type" {
  description = "AMI type for EKS node group"
  type        = string
  default     = "AL2_x86_64"

  validation {
    condition = contains([
      "AL2_x86_64", "AL2_x86_64_GPU", "AL2_ARM_64",
      "CUSTOM", "BOTTLEROCKET_ARM_64", "BOTTLEROCKET_x86_64"
    ], var.eks_ami_type)
    error_message = "AMI type must be a valid EKS AMI type."
  }
}

variable "eks_node_disk_size" {
  description = "Disk size in GB for EKS worker nodes"
  type        = number
  default     = 20

  validation {
    condition     = var.eks_node_disk_size >= 20 && var.eks_node_disk_size <= 2000
    error_message = "Node disk size must be between 20 and 2000 GB."
  }
}

# EKS Add-on Versions
variable "vpc_cni_addon_version" {
  description = "Version of VPC CNI add-on"
  type        = string
  default     = "v1.18.0-eksbuild.1"
}

variable "coredns_addon_version" {
  description = "Version of CoreDNS add-on"
  type        = string
  default     = "v1.11.1-eksbuild.4"
}

variable "kube_proxy_addon_version" {
  description = "Version of kube-proxy add-on"
  type        = string
  default     = "v1.29.0-eksbuild.1"
}

variable "ebs_csi_driver_addon_version" {
  description = "Version of EBS CSI driver add-on"
  type        = string
  default     = "v1.28.0-eksbuild.1"
}

# EKS Alarm Variables
variable "eks_cpu_threshold" {
  description = "CPU utilization threshold for EKS alarm (percentage)"
  type        = number
  default     = 80

  validation {
    condition     = var.eks_cpu_threshold > 0 && var.eks_cpu_threshold <= 100
    error_message = "EKS CPU threshold must be between 1 and 100."
  }
}

variable "eks_memory_threshold" {
  description = "Memory utilization threshold for EKS alarm (percentage)"
  type        = number
  default     = 80

  validation {
    condition     = var.eks_memory_threshold > 0 && var.eks_memory_threshold <= 100
    error_message = "EKS memory threshold must be between 1 and 100."
  }
}

variable "eks_alarm_evaluation_periods" {
  description = "Number of evaluation periods for EKS alarms"
  type        = number
  default     = 2

  validation {
    condition     = var.eks_alarm_evaluation_periods > 0
    error_message = "EKS alarm evaluation periods must be greater than 0."
  }
}

variable "eks_alarm_period" {
  description = "Period for EKS alarm evaluation in seconds"
  type        = number
  default     = 300

  validation {
    condition     = var.eks_alarm_period >= 60
    error_message = "EKS alarm period must be at least 60 seconds."
  }
}

# Cognito Configuration Variables
variable "create_cognito_user_pool" {
  description = "Create Cognito User Pool for user authentication"
  type        = bool
  default     = true
}

variable "create_cognito_identity_pool" {
  description = "Create Cognito Identity Pool for AWS service access"
  type        = bool
  default     = true
}

variable "create_cognito_resource_server" {
  description = "Create Cognito Resource Server for API access"
  type        = bool
  default     = true
}

variable "cognito_user_pool_name" {
  description = "Name of the Cognito User Pool"
  type        = string
  default     = "groceryoptima-users"
}

variable "cognito_user_pool_client_name" {
  description = "Name of the Cognito User Pool Client"
  type        = string
  default     = "groceryoptima-client"
}

variable "cognito_identity_pool_name" {
  description = "Name of the Cognito Identity Pool"
  type        = string
  default     = "groceryoptima-identity-pool"
}

variable "cognito_resource_server_identifier" {
  description = "Identifier for the Cognito Resource Server"
  type        = string
  default     = "groceryoptima-api"
}

variable "cognito_resource_server_name" {
  description = "Name of the Cognito Resource Server"
  type        = string
  default     = "GroceryOptima API"
}

# Cognito User Pool Configuration
variable "cognito_username_attributes" {
  description = "Attributes that can be used as username"
  type        = list(string)
  default     = ["email"]
}

variable "cognito_auto_verified_attributes" {
  description = "Attributes to auto-verify"
  type        = list(string)
  default     = ["email"]
}

variable "cognito_mfa_configuration" {
  description = "MFA configuration for user pool"
  type        = string
  default     = "OFF"

  validation {
    condition     = contains(["OFF", "ON", "OPTIONAL"], var.cognito_mfa_configuration)
    error_message = "MFA configuration must be OFF, ON, or OPTIONAL."
  }
}

# Cognito Password Policy
variable "cognito_password_minimum_length" {
  description = "Minimum password length"
  type        = number
  default     = 8

  validation {
    condition     = var.cognito_password_minimum_length >= 6 && var.cognito_password_minimum_length <= 99
    error_message = "Password minimum length must be between 6 and 99."
  }
}

variable "cognito_password_require_uppercase" {
  description = "Require uppercase characters in password"
  type        = bool
  default     = true
}

variable "cognito_password_require_lowercase" {
  description = "Require lowercase characters in password"
  type        = bool
  default     = true
}

variable "cognito_password_require_numbers" {
  description = "Require numbers in password"
  type        = bool
  default     = true
}

variable "cognito_password_require_symbols" {
  description = "Require symbols in password"
  type        = bool
  default     = false
}

variable "cognito_temporary_password_validity_days" {
  description = "Validity period for temporary passwords in days"
  type        = number
  default     = 7

  validation {
    condition     = var.cognito_temporary_password_validity_days >= 1 && var.cognito_temporary_password_validity_days <= 365
    error_message = "Temporary password validity must be between 1 and 365 days."
  }
}

# Cognito Device Configuration
variable "cognito_device_challenge_required" {
  description = "Require device challenge on new devices"
  type        = bool
  default     = false
}

variable "cognito_device_only_remembered_on_user_prompt" {
  description = "Only remember devices when user prompts"
  type        = bool
  default     = false
}

# Cognito Custom Attributes
variable "cognito_custom_attributes" {
  description = "Custom attributes for user pool"
  type = list(object({
    name                     = string
    attribute_data_type      = string
    developer_only_attribute = bool
    mutable                  = bool
    required                 = bool
  }))
  default = [
    {
      name                     = "preferred_stores"
      attribute_data_type      = "String"
      developer_only_attribute = false
      mutable                  = true
      required                 = false
    },
    {
      name                     = "shopping_preferences"
      attribute_data_type      = "String"
      developer_only_attribute = false
      mutable                  = true
      required                 = false
    }
  ]
}

# Cognito Verification Messages
variable "cognito_verification_email_option" {
  description = "Default email option for verification"
  type        = string
  default     = "CONFIRM_WITH_LINK"

  validation {
    condition     = contains(["CONFIRM_WITH_CODE", "CONFIRM_WITH_LINK"], var.cognito_verification_email_option)
    error_message = "Verification email option must be CONFIRM_WITH_CODE or CONFIRM_WITH_LINK."
  }
}

variable "cognito_verification_email_subject" {
  description = "Subject line for verification email"
  type        = string
  default     = "Verify your GroceryOptima account"
}

variable "cognito_verification_email_message" {
  description = "Message template for verification email"
  type        = string
  default     = "Please click the link below to verify your email address. {##Verify Email##}"
}

variable "cognito_verification_sms_message" {
  description = "Message template for verification SMS"
  type        = string
  default     = "Your verification code is {####}"
}

# Cognito Client Configuration
variable "cognito_client_generate_secret" {
  description = "Generate client secret for user pool client"
  type        = bool
  default     = false
}

variable "cognito_explicit_auth_flows" {
  description = "Explicit authentication flows for client"
  type        = list(string)
  default     = ["ALLOW_USER_PASSWORD_AUTH", "ALLOW_REFRESH_TOKEN_AUTH", "ALLOW_USER_SRP_AUTH"]
}

variable "cognito_access_token_validity_hours" {
  description = "Validity period for access tokens in hours"
  type        = number
  default     = 1

  validation {
    condition     = var.cognito_access_token_validity_hours >= 1 && var.cognito_access_token_validity_hours <= 87600
    error_message = "Access token validity must be between 1 and 87600 hours."
  }
}

variable "cognito_id_token_validity_hours" {
  description = "Validity period for ID tokens in hours"
  type        = number
  default     = 1

  validation {
    condition     = var.cognito_id_token_validity_hours >= 1 && var.cognito_id_token_validity_hours <= 87600
    error_message = "ID token validity must be between 1 and 87600 hours."
  }
}

variable "cognito_refresh_token_validity_days" {
  description = "Validity period for refresh tokens in days"
  type        = number
  default     = 30

  validation {
    condition     = var.cognito_refresh_token_validity_days >= 1 && var.cognito_refresh_token_validity_days <= 3650
    error_message = "Refresh token validity must be between 1 and 3650 days."
  }
}

# Cognito OAuth Configuration
variable "cognito_allowed_oauth_flows" {
  description = "Allowed OAuth flows"
  type        = list(string)
  default     = ["code", "implicit"]
}

variable "cognito_allowed_oauth_flows_user_pool_client" {
  description = "Enable OAuth flows for user pool client"
  type        = bool
  default     = true
}

variable "cognito_allowed_oauth_scopes" {
  description = "Allowed OAuth scopes"
  type        = list(string)
  default     = ["email", "openid", "profile", "aws.cognito.signin.user.admin"]
}

variable "cognito_callback_urls" {
  description = "OAuth callback URLs"
  type        = list(string)
  default     = ["https://localhost:3000/auth/callback"]
}

variable "cognito_logout_urls" {
  description = "OAuth logout URLs"
  type        = list(string)
  default     = ["https://localhost:3000/logout"]
}

variable "cognito_supported_identity_providers" {
  description = "Supported identity providers"
  type        = list(string)
  default     = ["COGNITO"]
}

# Cognito Attributes
variable "cognito_read_attributes" {
  description = "Readable attributes"
  type        = list(string)
  default     = ["email", "email_verified", "given_name", "family_name", "preferred_username", "custom:preferred_stores", "custom:shopping_preferences"]
}

variable "cognito_write_attributes" {
  description = "Writable attributes"
  type        = list(string)
  default     = ["email", "given_name", "family_name", "preferred_username", "custom:preferred_stores", "custom:shopping_preferences"]
}

variable "cognito_prevent_user_existence_errors" {
  description = "Prevent user existence errors"
  type        = string
  default     = "ENABLED"

  validation {
    condition     = contains(["ENABLED", "LEGACY"], var.cognito_prevent_user_existence_errors)
    error_message = "Prevent user existence errors must be ENABLED or LEGACY."
  }
}

# Cognito Identity Pool Configuration
variable "cognito_allow_unauthenticated_identities" {
  description = "Allow unauthenticated identities"
  type        = bool
  default     = false
}

variable "cognito_allow_classic_flow" {
  description = "Allow classic flow for identity pool"
  type        = bool
  default     = false
}

variable "cognito_server_side_token_check" {
  description = "Enable server-side token check"
  type        = bool
  default     = true
}

variable "cognito_openid_connect_provider_arns" {
  description = "ARNs of OpenID Connect providers"
  type        = list(string)
  default     = []
}

variable "cognito_saml_provider_arns" {
  description = "ARNs of SAML providers"
  type        = list(string)
  default     = []
}

variable "cognito_developer_provider_name" {
  description = "Developer provider name"
  type        = string
  default     = ""
}

# Cognito IAM Policies
variable "cognito_authenticated_user_policies" {
  description = "Managed policies for authenticated users"
  type        = list(string)
  default     = [
    "arn:aws:iam::aws:policy/CloudWatchReadOnlyAccess"
  ]
}

variable "cognito_unauthenticated_user_policies" {
  description = "Managed policies for unauthenticated users"
  type        = list(string)
  default     = []
}

# Cognito Resource Server Scopes
variable "cognito_resource_server_scopes" {
  description = "Custom scopes for resource server"
  type = list(object({
    scope_name        = string
    scope_description = string
  }))
  default = [
    {
      scope_name        = "shopping:read"
      scope_description = "Read shopping lists and optimizations"
    },
    {
      scope_name        = "shopping:write"
      scope_description = "Create and modify shopping lists"
    },
    {
      scope_name        = "profile:read"
      scope_description = "Read user profile information"
    },
    {
      scope_name        = "profile:write"
      scope_description = "Update user profile information"
    }
  ]
}

# Cognito Domain Configuration
variable "cognito_create_domain" {
  description = "Create Cognito domain for hosted UI"
  type        = bool
  default     = false
}

variable "cognito_domain" {
  description = "Custom domain for Cognito hosted UI"
  type        = string
  default     = ""
}

variable "cognito_certificate_arn" {
  description = "ARN of ACM certificate for custom domain"
  type        = string
  default     = ""
}

# Cognito Advanced Security
variable "enable_cognito_advanced_security" {
  description = "Enable Cognito Advanced Security"
  type        = bool
  default     = false
}

variable "cognito_advanced_security_mode" {
  description = "Advanced security mode"
  type        = string
  default     = "AUDIT"

  validation {
    condition     = contains(["OFF", "AUDIT", "ENFORCED"], var.cognito_advanced_security_mode)
    error_message = "Advanced security mode must be OFF, AUDIT, or ENFORCED."
  }
}

# Cognito Analytics (Pinpoint)
variable "cognito_enable_pinpoint" {
  description = "Enable Pinpoint analytics for Cognito"
  type        = bool
  default     = false
}

variable "cognito_pinpoint_application_id" {
  description = "Pinpoint application ID for analytics"
  type        = string
  default     = ""
}

variable "cognito_pinpoint_external_id" {
  description = "External ID for Pinpoint integration"
  type        = string
  default     = ""
}

variable "cognito_pinpoint_user_data_shared" {
  description = "Share user data with Pinpoint"
  type        = bool
  default     = false
}

# Cognito Device Tracking
variable "cognito_enable_device_tracking" {
  description = "Enable device tracking for user pool client"
  type        = bool
  default     = false
}

# Cognito Lambda Triggers
variable "cognito_enable_post_authentication_trigger" {
  description = "Enable post-authentication Lambda trigger"
  type        = bool
  default     = false
}

# Cognito Alarm Variables
variable "cognito_sign_in_failures_threshold" {
  description = "Threshold for sign-in failures alarm"
  type        = number
  default     = 10

  validation {
    condition     = var.cognito_sign_in_failures_threshold >= 1
    error_message = "Sign-in failures threshold must be at least 1."
  }
}

variable "cognito_sign_ups_threshold" {
  description = "Threshold for sign-ups alarm"
  type        = number
  default     = 100

  validation {
    condition     = var.cognito_sign_ups_threshold >= 1
    error_message = "Sign-ups threshold must be at least 1."
  }
}

variable "cognito_alarm_evaluation_periods" {
  description = "Number of evaluation periods for Cognito alarms"
  type        = number
  default     = 5

  validation {
    condition     = var.cognito_alarm_evaluation_periods >= 1
    error_message = "Cognito alarm evaluation periods must be at least 1."
  }
}

variable "cognito_alarm_period" {
  description = "Period for Cognito alarm evaluation in seconds"
  type        = number
  default     = 300

  validation {
    condition     = var.cognito_alarm_period >= 60
    error_message = "Cognito alarm period must be at least 60 seconds."
  }
}

# Secrets Manager Configuration Variables
variable "create_secrets_manager" {
  description = "Create AWS Secrets Manager secrets for sensitive configuration"
  type        = bool
  default     = true
}

variable "secrets_replica_regions" {
  description = "List of regions to replicate secrets for disaster recovery"
  type        = list(string)
  default     = []
}

variable "secrets_key_rotation_enabled" {
  description = "Enable automatic key rotation for Secrets Manager KMS key"
  type        = bool
  default     = true
}

variable "enable_secrets_rotation" {
  description = "Enable automatic rotation for database credentials"
  type        = bool
  default     = false
}

variable "secrets_rotation_interval_days" {
  description = "Number of days between automatic secret rotations"
  type        = number
  default     = 30

  validation {
    condition     = var.secrets_rotation_interval_days >= 1 && var.secrets_rotation_interval_days <= 365
    error_message = "Rotation interval must be between 1 and 365 days."
  }
}

# API Keys and Secrets
variable "google_maps_api_key" {
  description = "Google Maps API key for routing and maps functionality"
  type        = string
  default     = ""
  sensitive   = true
}

variable "openai_api_key" {
  description = "OpenAI API key for AI-powered item parsing"
  type        = string
  default     = ""
  sensitive   = true
}

variable "bedrock_agent_api_key" {
  description = "AWS Bedrock API key for agent orchestration"
  type        = string
  default     = ""
  sensitive   = true
}

variable "jwt_secret" {
  description = "JWT secret for token signing and verification"
  type        = string
  default     = ""
  sensitive   = true
}

variable "encryption_key" {
  description = "Application-level encryption key for sensitive data"
  type        = string
  default     = ""
  sensitive   = true
}

variable "webhook_secret" {
  description = "Webhook secret for validating incoming webhooks"
  type        = string
  default     = ""
  sensitive   = true
}

variable "slack_webhook_url" {
  description = "Slack webhook URL for notifications and alerts"
  type        = string
  default     = ""
  sensitive   = true
}

variable "datadog_api_key" {
  description = "Datadog API key for application monitoring"
  type        = string
  default     = ""
  sensitive   = true
}

# Agent Configuration Variables
variable "item_parser_model_endpoint" {
  description = "Endpoint for item parser AI model"
  type        = string
  default     = ""
}

variable "item_parser_api_key" {
  description = "API key for item parser service"
  type        = string
  default     = ""
  sensitive   = true
}

variable "item_parser_confidence_threshold" {
  description = "Confidence threshold for item parser (0.0-1.0)"
  type        = number
  default     = 0.85

  validation {
    condition     = var.item_parser_confidence_threshold >= 0.0 && var.item_parser_confidence_threshold <= 1.0
    error_message = "Confidence threshold must be between 0.0 and 1.0."
  }
}

variable "catalog_matching_similarity_threshold" {
  description = "Similarity threshold for catalog matching (0.0-1.0)"
  type        = number
  default     = 0.8

  validation {
    condition     = var.catalog_matching_similarity_threshold >= 0.0 && var.catalog_matching_similarity_threshold <= 1.0
    error_message = "Similarity threshold must be between 0.0 and 1.0."
  }
}

variable "catalog_matching_cache_ttl" {
  description = "Cache TTL for catalog matching in seconds"
  type        = number
  default     = 3600
}

variable "price_availability_store_apis" {
  description = "Map of store APIs for price availability checking"
  type        = map(any)
  default     = {}
}

variable "price_availability_cache_ttl" {
  description = "Cache TTL for price availability in seconds"
  type        = number
  default     = 1800
}

variable "price_availability_rate_limits" {
  description = "Rate limits for store APIs (requests per minute)"
  type        = map(number)
  default     = {}
}

variable "routing_fuel_cost_per_gallon" {
  description = "Average fuel cost per gallon for routing calculations"
  type        = number
  default     = 3.50
}

variable "routing_vehicle_efficiency" {
  description = "Vehicle fuel efficiency in miles per gallon"
  type        = number
  default     = 25.0
}

variable "multi_store_max_stores" {
  description = "Maximum number of stores to consider in optimization"
  type        = number
  default     = 10
}

variable "multi_store_optimization_timeout" {
  description = "Timeout for multi-store optimization in seconds"
  type        = number
  default     = 300
}

variable "multi_store_parallel_processing" {
  description = "Enable parallel processing for multi-store optimization"
  type        = bool
  default     = true
}

variable "store_integration_supported_stores" {
  description = "List of supported store identifiers"
  type        = list(string)
  default     = ["walmart", "target", "costco", "kroger", "safeway"]
}

variable "store_integration_api_timeouts" {
  description = "API timeouts for store integrations in seconds"
  type        = map(number)
  default     = {
    walmart = 30
    target  = 30
    costco  = 30
    kroger  = 30
    safeway = 30
  }
}

variable "store_integration_retry_attempts" {
  description = "Maximum retry attempts for store API calls"
  type        = number
  default     = 3
}

variable "orchestration_max_concurrent_agents" {
  description = "Maximum number of concurrent agents in orchestration"
  type        = number
  default     = 5
}

variable "orchestration_timeout_seconds" {
  description = "Timeout for agent orchestration in seconds"
  type        = number
  default     = 600
}

variable "orchestration_retry_policy" {
  description = "Retry policy configuration for orchestration"
  type        = map(any)
  default = {
    max_attempts     = 3
    backoff_rate     = 2.0
    initial_delay_ms = 1000
  }
}

# Third-party Integration Variables
variable "stripe_publishable_key" {
  description = "Stripe publishable key for payment processing"
  type        = string
  default     = ""
  sensitive   = true
}

variable "stripe_secret_key" {
  description = "Stripe secret key for payment processing"
  type        = string
  default     = ""
  sensitive   = true
}

variable "stripe_webhook_secret" {
  description = "Stripe webhook secret for validating webhook events"
  type        = string
  default     = ""
  sensitive   = true
}

variable "sendgrid_api_key" {
  description = "SendGrid API key for email delivery"
  type        = string
  default     = ""
  sensitive   = true
}

variable "sendgrid_from_email" {
  description = "From email address for SendGrid"
  type        = string
  default     = ""
}

variable "sendgrid_from_name" {
  description = "From name for SendGrid emails"
  type        = string
  default     = "GroceryOptima"
}

variable "twilio_account_sid" {
  description = "Twilio account SID for SMS functionality"
  type        = string
  default     = ""
  sensitive   = true
}

variable "twilio_auth_token" {
  description = "Twilio auth token for SMS functionality"
  type        = string
  default     = ""
  sensitive   = true
}

variable "twilio_phone_number" {
  description = "Twilio phone number for SMS sending"
  type        = string
  default     = ""
  sensitive   = true
}

variable "redis_password" {
  description = "Redis password for authentication"
  type        = string
  default     = ""
  sensitive   = true
}

# Secrets Manager Alarm Variables
variable "secrets_access_denied_threshold" {
  description = "Threshold for secrets access denied alarm"
  type        = number
  default     = 5

  validation {
    condition     = var.secrets_access_denied_threshold >= 1
    error_message = "Access denied threshold must be at least 1."
  }
}

variable "secrets_alarm_evaluation_periods" {
  description = "Number of evaluation periods for secrets alarms"
  type        = number
  default     = 5

  validation {
    condition     = var.secrets_alarm_evaluation_periods >= 1
    error_message = "Secrets alarm evaluation periods must be at least 1."
  }
}

variable "secrets_alarm_period" {
  description = "Period for secrets alarm evaluation in seconds"
  type        = number
  default     = 300

  validation {
    condition     = var.secrets_alarm_period >= 60
    error_message = "Secrets alarm period must be at least 60 seconds."
  }
}

# CloudWatch Monitoring Configuration Variables
variable "create_cloudwatch_monitoring" {
  description = "Create comprehensive CloudWatch monitoring and logging infrastructure"
  type        = bool
  default     = true
}

variable "create_cloudwatch_dashboard" {
  description = "Create CloudWatch dashboard for monitoring metrics"
  type        = bool
  default     = true
}

variable "create_composite_alarm" {
  description = "Create composite alarm for overall system health"
  type        = bool
  default     = true
}

variable "enable_xray" {
  description = "Enable AWS X-Ray tracing for distributed systems"
  type        = bool
  default     = false
}

variable "enable_vpc_flow_logs" {
  description = "Enable VPC flow logs for network monitoring"
  type        = bool
  default     = true
}

variable "enable_rds_event_subscription" {
  description = "Enable RDS event subscription for database monitoring"
  type        = bool
  default     = true
}

variable "cloudwatch_log_retention_days" {
  description = "Number of days to retain CloudWatch logs"
  type        = number
  default     = 30

  validation {
    condition     = contains([1, 3, 5, 7, 14, 30, 60, 90, 120, 150, 180, 365, 400, 545, 731, 1827, 3653], var.cloudwatch_log_retention_days)
    error_message = "Log retention must be one of the allowed values."
  }
}

# Alarm Thresholds Configuration
variable "rds_cpu_threshold" {
  description = "CPU utilization threshold for RDS alarm (percentage)"
  type        = number
  default     = 80

  validation {
    condition     = var.rds_cpu_threshold > 0 && var.rds_cpu_threshold <= 100
    error_message = "RDS CPU threshold must be between 1 and 100."
  }
}

variable "rds_free_storage_threshold" {
  description = "Free storage space threshold for RDS alarm (bytes)"
  type        = number
  default     = 2000000000  # 2GB

  validation {
    condition     = var.rds_free_storage_threshold > 0
    error_message = "RDS free storage threshold must be greater than 0."
  }
}

variable "redis_cpu_threshold" {
  description = "CPU utilization threshold for Redis alarm (percentage)"
  type        = number
  default     = 80

  validation {
    condition     = var.redis_cpu_threshold > 0 && var.redis_cpu_threshold <= 100
    error_message = "Redis CPU threshold must be between 1 and 100."
  }
}

variable "redis_memory_threshold" {
  description = "Memory utilization threshold for Redis alarm (percentage)"
  type        = number
  default     = 80

  validation {
    condition     = var.redis_memory_threshold > 0 && var.redis_memory_threshold <= 100
    error_message = "Redis memory threshold must be between 1 and 100."
  }
}

variable "opensearch_cpu_threshold" {
  description = "CPU utilization threshold for OpenSearch alarm (percentage)"
  type        = number
  default     = 80

  validation {
    condition     = var.opensearch_cpu_threshold > 0 && var.opensearch_cpu_threshold <= 100
    error_message = "OpenSearch CPU threshold must be between 1 and 100."
  }
}

variable "opensearch_free_storage_threshold" {
  description = "Free storage space threshold for OpenSearch alarm (bytes)"
  type        = number
  default     = 50000000000  # 50GB

  validation {
    condition     = var.opensearch_free_storage_threshold > 0
    error_message = "OpenSearch free storage threshold must be greater than 0."
  }
}

variable "api_5xx_threshold" {
  description = "5XX error count threshold for API Gateway alarm"
  type        = number
  default     = 10

  validation {
    condition     = var.api_5xx_threshold >= 1
    error_message = "API 5XX threshold must be at least 1."
  }
}

variable "api_latency_threshold" {
  description = "Latency threshold for API Gateway alarm (milliseconds)"
  type        = number
  default     = 3000  # 3 seconds

  validation {
    condition     = var.api_latency_threshold > 0
    error_message = "API latency threshold must be greater than 0."
  }
}

# Monitoring Alarm Configuration
variable "alarm_email" {
  description = "Email address for monitoring alerts (leave empty to disable email notifications)"
  type        = string
  default     = ""
}

variable "alarm_evaluation_periods" {
  description = "Number of evaluation periods for monitoring alarms"
  type        = number
  default     = 2

  validation {
    condition     = var.alarm_evaluation_periods >= 1
    error_message = "Alarm evaluation periods must be at least 1."
  }
}

variable "alarm_period" {
  description = "Period for alarm evaluation in seconds"
  type        = number
  default     = 300

  validation {
    condition     = var.alarm_period >= 60
    error_message = "Alarm period must be at least 60 seconds."
  }
}

# X-Ray Configuration
variable "xray_sampling_rate" {
  description = "X-Ray sampling rate (0.0 to 1.0)"
  type        = number
  default     = 0.1

  validation {
    condition     = var.xray_sampling_rate >= 0.0 && var.xray_sampling_rate <= 1.0
    error_message = "X-Ray sampling rate must be between 0.0 and 1.0."
  }
}

variable "xray_reservoir_size" {
  description = "X-Ray reservoir size for sampling"
  type        = number
  default     = 100

  validation {
    condition     = var.xray_reservoir_size >= 1
    error_message = "X-Ray reservoir size must be at least 1."
  }
}

# Dashboard Configuration
variable "dashboard_refresh_interval" {
  description = "Dashboard refresh interval in seconds"
  type        = number
  default     = 300

  validation {
    condition     = var.dashboard_refresh_interval >= 60
    error_message = "Dashboard refresh interval must be at least 60 seconds."
  }
}

# Log Group Configuration
variable "enable_log_group_encryption" {
  description = "Enable encryption for CloudWatch log groups"
  type        = bool
  default     = true
}

variable "log_group_kms_key_rotation" {
  description = "Enable key rotation for log group KMS key"
  type        = bool
  default     = true
}

# Event Rule Configuration
variable "enable_event_rules" {
  description = "Enable CloudWatch event rules for automated monitoring"
  type        = bool
  default     = true
}

variable "event_rule_state" {
  description = "State of CloudWatch event rules (ENABLED or DISABLED)"
  type        = string
  default     = "ENABLED"

  validation {
    condition     = contains(["ENABLED", "DISABLED"], var.event_rule_state)
    error_message = "Event rule state must be ENABLED or DISABLED."
  }
}

# Notification Configuration
variable "enable_sns_notifications" {
  description = "Enable SNS notifications for monitoring alerts"
  type        = bool
  default     = true
}

variable "sns_topic_display_name" {
  description = "Display name for SNS topic"
  type        = string
  default     = "GroceryOptima Monitoring Alerts"
}

variable "notification_protocols" {
  description = "List of notification protocols (email, sms, etc.)"
  type        = list(string)
  default     = ["email"]
}

variable "notification_endpoints" {
  description = "List of notification endpoints (emails, phone numbers, etc.)"
  type        = list(string)
  default     = []
}

# Custom Metrics Configuration
variable "enable_custom_metrics" {
  description = "Enable custom CloudWatch metrics for application-specific monitoring"
  type        = bool
  default     = true
}

variable "custom_metrics_namespace" {
  description = "Namespace for custom CloudWatch metrics"
  type        = string
  default     = "GroceryOptima/Application"
}

# Anomaly Detection Configuration
variable "enable_anomaly_detection" {
  description = "Enable CloudWatch anomaly detection for metrics"
  type        = bool
  default     = false
}

variable "anomaly_detection_band_width" {
  description = "Anomaly detection band width (1-3)"
  type        = number
  default     = 2

  validation {
    condition     = var.anomaly_detection_band_width >= 1 && var.anomaly_detection_band_width <= 3
    error_message = "Anomaly detection band width must be between 1 and 3."
  }
}

# Monitoring Cost Optimization
variable "enable_monitoring_cost_optimization" {
  description = "Enable cost optimization for CloudWatch monitoring"
  type        = bool
  default     = true
}

variable "detailed_monitoring_interval" {
  description = "Interval for detailed monitoring (60 or 300 seconds)"
  type        = number
  default     = 300

  validation {
    condition     = contains([60, 300], var.detailed_monitoring_interval)
    error_message = "Detailed monitoring interval must be 60 or 300 seconds."
  }
}

# OpenSearch Configuration Variables
variable "opensearch_engine_version" {
  description = "OpenSearch engine version"
  type        = string
  default     = "OpenSearch_2.11"

  validation {
    condition = can(regex("^OpenSearch_", var.opensearch_engine_version))
    error_message = "OpenSearch engine version must start with 'OpenSearch_'."
  }
}

variable "opensearch_dedicated_master_enabled" {
  description = "Enable dedicated master nodes for OpenSearch"
  type        = bool
  default     = false
}

variable "opensearch_master_instance_type" {
  description = "Instance type for dedicated master nodes"
  type        = string
  default     = "t3.small.search"

  validation {
    condition = can(regex("\\.search$", var.opensearch_master_instance_type))
    error_message = "Master instance type must be a valid OpenSearch instance type."
  }
}

variable "opensearch_master_instance_count" {
  description = "Number of dedicated master nodes"
  type        = number
  default     = 3

  validation {
    condition     = var.opensearch_master_instance_count == 0 || var.opensearch_master_instance_count >= 3
    error_message = "Master instance count must be 0 or at least 3."
  }
}

variable "opensearch_availability_zone_count" {
  description = "Number of availability zones for zone awareness"
  type        = number
  default     = 2

  validation {
    condition     = var.opensearch_availability_zone_count >= 2 && var.opensearch_availability_zone_count <= 3
    error_message = "Availability zone count must be between 2 and 3."
  }
}

variable "opensearch_volume_type" {
  description = "EBS volume type for OpenSearch"
  type        = string
  default     = "gp3"

  validation {
    condition     = contains(["gp2", "gp3", "io1"], var.opensearch_volume_type)
    error_message = "Volume type must be gp2, gp3, or io1."
  }
}

variable "opensearch_iops" {
  description = "IOPS for io1 volume type"
  type        = number
  default     = 3000

  validation {
    condition     = var.opensearch_iops >= 1000 && var.opensearch_iops <= 16000
    error_message = "IOPS must be between 1000 and 16000."
  }
}

variable "opensearch_allowed_cidr_blocks" {
  description = "CIDR blocks allowed to access OpenSearch"
  type        = list(string)
  default     = ["10.0.0.0/8"] # VPC CIDR range

  validation {
    condition = alltrue([
      for cidr in var.opensearch_allowed_cidr_blocks : can(cidrnetmask(cidr))
    ])
    error_message = "All CIDR blocks must be valid."
  }
}

variable "opensearch_advanced_security_enabled" {
  description = "Enable advanced security options for OpenSearch"
  type        = bool
  default     = false
}

variable "opensearch_internal_user_database_enabled" {
  description = "Enable internal user database for OpenSearch"
  type        = bool
  default     = false
}

variable "opensearch_master_user_arn" {
  description = "ARN of the master user for OpenSearch"
  type        = string
  default     = ""
}

variable "opensearch_auto_tune_enabled" {
  description = "Enable Auto-Tune for OpenSearch"
  type        = bool
  default     = true
}

variable "opensearch_log_retention_days" {
  description = "Retention period for OpenSearch CloudWatch logs in days"
  type        = number
  default     = 30

  validation {
    condition     = contains([1, 3, 5, 7, 14, 30, 60, 90, 120, 150, 180, 365, 400, 545, 731, 1827, 3653], var.opensearch_log_retention_days)
    error_message = "Log retention must be one of the valid CloudWatch retention values."
  }
}

# OpenSearch Alarm Variables
variable "opensearch_cpu_threshold" {
  description = "CPU utilization threshold for OpenSearch alarm (percentage)"
  type        = number
  default     = 80

  validation {
    condition     = var.opensearch_cpu_threshold > 0 && var.opensearch_cpu_threshold <= 100
    error_message = "OpenSearch CPU threshold must be between 1 and 100."
  }
}

variable "opensearch_storage_threshold_bytes" {
  description = "Free storage space threshold for OpenSearch alarm (bytes)"
  type        = number
  default     = 2000000000 # 2GB

  validation {
    condition     = var.opensearch_storage_threshold_bytes > 0
    error_message = "OpenSearch storage threshold must be greater than 0."
  }
}

variable "opensearch_alarm_evaluation_periods" {
  description = "Number of evaluation periods for OpenSearch alarms"
  type        = number
  default     = 2

  validation {
    condition     = var.opensearch_alarm_evaluation_periods > 0
    error_message = "OpenSearch alarm evaluation periods must be greater than 0."
  }
}

variable "opensearch_alarm_period" {
  description = "Period for OpenSearch alarm evaluation in seconds"
  type        = number
  default     = 300

  validation {
    condition     = var.opensearch_alarm_period >= 60
    error_message = "OpenSearch alarm period must be at least 60 seconds."
  }
}
