# Outputs for GroceryOptima High-Level Architecture
# Terraform outputs for resource references and integration

output "bedrock_agent_core_role_arn" {
  description = "ARN of the Bedrock AgentCore service role"
  value       = aws_iam_role.bedrock_agent_core_role.arn
}

output "bedrock_agent_core_role_name" {
  description = "Name of the Bedrock AgentCore service role"
  value       = aws_iam_role.bedrock_agent_core_role.name
}

output "agent_development_role_arn" {
  description = "ARN of the agent development role"
  value       = aws_iam_role.agent_development_role.arn
}

output "agent_development_role_name" {
  description = "Name of the agent development role"
  value       = aws_iam_role.agent_development_role.name
}

output "engineering_group_name" {
  description = "Name of the engineering IAM group"
  value       = aws_iam_group.engineering_group.name
}

output "engineering_group_arn" {
  description = "ARN of the engineering IAM group"
  value       = aws_iam_group.engineing_group.arn
}

output "bedrock_policy_arn" {
  description = "ARN of the Bedrock AgentCore policy"
  value       = aws_iam_policy.bedrock_agent_core_policy.arn
}

output "agent_development_policy_arn" {
  description = "ARN of the agent development policy"
  value       = aws_iam_policy.agent_development_policy.arn
}

output "agent_artifacts_bucket_name" {
  description = "Name of the S3 bucket for agent artifacts"
  value       = aws_s3_bucket.agent_artifacts.bucket
}

output "agent_artifacts_bucket_arn" {
  description = "ARN of the S3 bucket for agent artifacts"
  value       = aws_s3_bucket.agent_artifacts.arn
}

output "terraform_state_bucket_name" {
  description = "Name of the S3 bucket for Terraform state (if created)"
  value       = length(aws_s3_bucket.terraform_state) > 0 ? aws_s3_bucket.terraform_state[0].bucket : "not-created"
}

output "bedrock_log_group_name" {
  description = "Name of the CloudWatch log group for Bedrock operations"
  value       = aws_cloudwatch_log_group.bedrock_logs.name
}

output "bedrock_log_group_arn" {
  description = "ARN of the CloudWatch log group for Bedrock operations"
  value       = aws_cloudwatch_log_group.bedrock_logs.arn
}

output "account_id" {
  description = "AWS Account ID"
  value       = data.aws_caller_identity.current.account_id
}

output "region" {
  description = "AWS Region"
  value       = var.aws_region
}

output "environment" {
  description = "Environment name"
  value       = var.environment
}

output "project_name" {
  description = "Project name"
  value       = var.project_name
}

# Agent Configuration Outputs
output "max_agents_per_environment" {
  description = "Maximum number of agents that can be deployed per environment"
  value       = var.max_agents_per_environment
}

output "agent_timeout_seconds" {
  description = "Default timeout for agent operations in seconds"
  value       = var.agent_timeout_seconds
}

# Resource Naming Outputs
output "resource_name_prefix" {
  description = "Prefix used for all resource names"
  value       = var.resource_name_prefix
}

# Network Configuration Outputs
output "vpc_cidr" {
  description = "CIDR block used for VPC (when VPC is created in future tasks)"
  value       = var.vpc_cidr
}

# Database Configuration Outputs
output "db_instance_class" {
  description = "RDS instance class for PostgreSQL database"
  value       = var.db_instance_class
}

output "db_allocated_storage" {
  description = "Allocated storage for RDS database in GB"
  value       = var.db_allocated_storage
}

# Cache Configuration Outputs
output "redis_node_type" {
  description = "ElastiCache Redis node type"
  value       = var.redis_node_type
}

output "redis_num_cache_nodes" {
  description = "Number of cache nodes in Redis cluster"
  value       = var.redis_num_cache_nodes
}

# Search Configuration Outputs
output "opensearch_instance_type" {
  description = "OpenSearch instance type"
  value       = var.opensearch_instance_type
}

output "opensearch_instance_count" {
  description = "Number of OpenSearch instances"
  value       = var.opensearch_instance_count
}

output "opensearch_ebs_volume_size" {
  description = "EBS volume size for OpenSearch in GB"
  value       = var.opensearch_ebs_volume_size
}

# Security Configuration Outputs
output "enable_encryption" {
  description = "Whether encryption is enabled for resources"
  value       = var.enable_encryption
}

output "enable_backup" {
  description = "Whether automated backups are enabled"
  value       = var.enable_backup
}

output "backup_retention_days" {
  description = "Retention period for automated backups in days"
  value       = var.backup_retention_days
}

# Cost Optimization Outputs
output "enable_cost_optimization" {
  description = "Whether cost optimization features are enabled"
  value       = var.enable_cost_optimization
}

output "non_prod_auto_shutdown" {
  description = "Auto-shutdown schedule for non-production environments"
  value       = var.non_prod_auto_shutdown
}

# Terraform State Outputs
output "terraform_state_configuration" {
  description = "Terraform backend configuration for reference"
  value = {
    bucket = length(aws_s3_bucket.terraform_state) > 0 ? aws_s3_bucket.terraform_state[0].bucket : "external-bucket"
    key    = "high-level-architecture/terraform.tfstate"
    region = var.aws_region
  }
}

# Summary Output
output "infrastructure_summary" {
  description = "Summary of created infrastructure components"
  value = {
    iam_roles_created    = 2
    iam_policies_created = 2
    iam_groups_created   = 1
    s3_buckets_created   = 1 + (var.create_terraform_state_bucket ? 1 : 0)
    log_groups_created   = 1
    environment          = var.environment
    region              = var.aws_region
    project             = var.project_name
  }
}

# Next Steps Output
output "next_steps" {
  description = "Recommended next steps after infrastructure setup"
  value = [
    "Configure AWS CLI with appropriate credentials",
    "Create terraform.tfvars file with environment-specific values",
    "Run 'terraform plan' to review infrastructure changes",
    "Run 'terraform apply' to create infrastructure",
    "Add users to the engineering IAM group",
    "Configure Bedrock AgentCore access for the service role",
    "Set up monitoring and alerting based on CloudWatch logs"
  ]
}

# Validation Commands Output
output "validation_commands" {
  description = "Commands to validate infrastructure setup"
  value = [
    "aws iam list-roles --query 'Roles[?contains(RoleName, `GroceryOptima`)].RoleName'",
    "aws s3 ls | grep groceryoptima",
    "aws logs describe-log-groups --log-group-name-prefix /aws/bedrock",
    "aws ec2 describe-vpcs --filters Name=tag:Name,Values=groceryoptima-vpc-${var.environment}",
    "aws ec2 describe-subnets --filters Name=vpc-id,Values=${aws_vpc.main.id}",
    "aws ec2 describe-security-groups --filters Name=vpc-id,Values=${aws_vpc.main.id}",
    "aws bedrock list-agents (after Bedrock setup)"
  ]
}

# VPC and Networking Outputs
output "vpc_id" {
  description = "ID of the VPC"
  value       = aws_vpc.main.id
}

output "vpc_arn" {
  description = "ARN of the VPC"
  value       = aws_vpc.main.arn
}

output "vpc_cidr_block" {
  description = "CIDR block of the VPC"
  value       = aws_vpc.main.cidr_block
}

output "public_subnet_ids" {
  description = "IDs of the public subnets"
  value       = aws_subnet.public[*].id
}

output "public_subnet_cidrs" {
  description = "CIDR blocks of the public subnets"
  value       = aws_subnet.public[*].cidr_block
}

output "private_subnet_ids" {
  description = "IDs of the private subnets"
  value       = aws_subnet.private[*].id
}

output "private_subnet_cidrs" {
  description = "CIDR blocks of the private subnets"
  value       = aws_subnet.private[*].cidr_block
}

output "database_subnet_ids" {
  description = "IDs of the database subnets"
  value       = aws_subnet.database[*].id
}

output "database_subnet_cidrs" {
  description = "CIDR blocks of the database subnets"
  value       = aws_subnet.database[*].cidr_block
}

output "elasticache_subnet_ids" {
  description = "IDs of the elasticache subnets"
  value       = aws_subnet.elasticache[*].id
}

output "elasticache_subnet_cidrs" {
  description = "CIDR blocks of the elasticache subnets"
  value       = aws_subnet.elasticache[*].cidr_block
}

output "availability_zones" {
  description = "List of availability zones used"
  value       = local.availability_zones
}

output "internet_gateway_id" {
  description = "ID of the Internet Gateway"
  value       = aws_internet_gateway.main.id
}

output "nat_gateway_ids" {
  description = "IDs of the NAT Gateways"
  value       = length(aws_nat_gateway.main) > 0 ? aws_nat_gateway.main[*].id : []
}

# Security Groups Outputs
output "security_group_alb_id" {
  description = "ID of the ALB security group"
  value       = aws_security_group.alb.id
}

output "security_group_frontend_id" {
  description = "ID of the frontend security group"
  value       = aws_security_group.frontend.id
}

output "security_group_backend_id" {
  description = "ID of the backend security group"
  value       = aws_security_group.backend.id
}

output "security_group_rds_id" {
  description = "ID of the RDS security group"
  value       = aws_security_group.rds.id
}

output "security_group_redis_id" {
  description = "ID of the Redis security group"
  value       = aws_security_group.redis.id
}

output "security_group_opensearch_id" {
  description = "ID of the OpenSearch security group"
  value       = aws_security_group.opensearch.id
}

output "security_group_eks_cluster_id" {
  description = "ID of the EKS cluster security group"
  value       = aws_security_group.eks_cluster.id
}

output "security_group_eks_nodes_id" {
  description = "ID of the EKS nodes security group"
  value       = aws_security_group.eks_nodes.id
}

# VPC Endpoints Outputs
output "vpc_endpoint_s3_id" {
  description = "ID of the S3 VPC endpoint"
  value       = aws_vpc_endpoint.s3.id
}

output "vpc_endpoint_dynamodb_id" {
  description = "ID of the DynamoDB VPC endpoint"
  value       = length(aws_vpc_endpoint.dynamodb) > 0 ? aws_vpc_endpoint.dynamodb[0].id : null
}

output "vpc_endpoint_logs_id" {
  description = "ID of the CloudWatch Logs VPC endpoint"
  value       = length(aws_vpc_endpoint.logs) > 0 ? aws_vpc_endpoint.logs[0].id : null
}

output "vpc_endpoint_ecr_dkr_id" {
  description = "ID of the ECR Docker VPC endpoint"
  value       = length(aws_vpc_endpoint.ecr_dkr) > 0 ? aws_vpc_endpoint.ecr_dkr[0].id : null
}

output "vpc_endpoint_ecr_api_id" {
  description = "ID of the ECR API VPC endpoint"
  value       = length(aws_vpc_endpoint.ecr_api) > 0 ? aws_vpc_endpoint.ecr_api[0].id : null
}

# Networking Summary Output
output "networking_summary" {
  description = "Summary of networking components"
  value = {
    vpc_id                   = aws_vpc.main.id
    public_subnets_count     = length(aws_subnet.public)
    private_subnets_count    = length(aws_subnet.private)
    database_subnets_count   = length(aws_subnet.database)
    elasticache_subnets_count = length(aws_subnet.elasticache)
    security_groups_count    = 8
    vpc_endpoints_count      = 2 + (var.create_terraform_state_bucket ? 1 : 0) + (var.enable_vpc_endpoints ? 3 : 0)
    nat_gateways_count       = var.enable_nat_gateway ? length(local.availability_zones) : 0
    availability_zones       = local.availability_zones
    environment              = var.environment
    region                   = var.aws_region
  }
}

# Network Architecture Output
output "network_architecture" {
  description = "Network architecture overview"
  value = {
    architecture = "Multi-tier VPC with public/private subnets"
    tiers = [
      {
        name        = "Public Tier"
        purpose     = "Internet-facing resources (ALB, NAT Gateways)"
        subnets     = aws_subnet.public[*].cidr_block
        internet_access = true
      },
      {
        name        = "Private Tier"
        purpose     = "Application and backend services"
        subnets     = aws_subnet.private[*].cidr_block
        internet_access = var.enable_nat_gateway
      },
      {
        name        = "Database Tier"
        purpose     = "Isolated database resources"
        subnets     = aws_subnet.database[*].cidr_block
        internet_access = false
      },
      {
        name        = "Cache Tier"
        purpose     = "ElastiCache Redis clusters"
        subnets     = aws_subnet.elasticache[*].cidr_block
        internet_access = false
      }
    ]
    security_features = [
      "Security Groups for each service tier",
      "Network ACLs for subnet-level security",
      "VPC Endpoints for secure AWS service access",
      "NAT Gateways for controlled outbound traffic",
      "Private DNS resolution"
    ]
  }
}

# RDS Database Outputs
output "rds_instance_id" {
  description = "RDS instance identifier"
  value       = aws_db_instance.main.identifier
}

output "rds_endpoint" {
  description = "RDS instance endpoint"
  value       = aws_db_instance.main.endpoint
}

output "rds_port" {
  description = "RDS instance port"
  value       = aws_db_instance.main.port
}

output "rds_database_name" {
  description = "RDS database name"
  value       = aws_db_instance.main.db_name
}

output "rds_username" {
  description = "RDS database username"
  value       = aws_db_instance.main.username
  sensitive   = true
}

output "rds_password" {
  description = "RDS database password"
  value       = random_password.db_password.result
  sensitive   = true
}

output "rds_arn" {
  description = "RDS instance ARN"
  value       = aws_db_instance.main.arn
}

output "rds_address" {
  description = "RDS instance address"
  value       = aws_db_instance.main.address
}

output "rds_subnet_group_name" {
  description = "RDS subnet group name"
  value       = var.create_database_subnet_group ? aws_db_subnet_group.main[0].name : null
}

output "rds_parameter_group_name" {
  description = "RDS parameter group name"
  value       = aws_db_parameter_group.main.name
}

output "rds_option_group_name" {
  description = "RDS option group name"
  value       = aws_db_option_group.main.name
}

output "rds_kms_key_arn" {
  description = "KMS key ARN for RDS encryption"
  value       = var.enable_encryption ? aws_kms_key.rds[0].arn : null
}

output "rds_enhanced_monitoring_role_arn" {
  description = "ARN of the RDS enhanced monitoring role"
  value       = var.enable_detailed_monitoring ? aws_iam_role.rds_enhanced_monitoring[0].arn : null
}

# RDS CloudWatch Alarms Outputs
output "rds_cpu_alarm_arn" {
  description = "ARN of the RDS CPU utilization alarm"
  value       = var.enable_detailed_monitoring ? aws_cloudwatch_metric_alarm.rds_cpu[0].arn : null
}

output "rds_storage_alarm_arn" {
  description = "ARN of the RDS storage space alarm"
  value       = var.enable_detailed_monitoring ? aws_cloudwatch_metric_alarm.rds_free_storage[0].arn : null
}

output "rds_connections_alarm_arn" {
  description = "ARN of the RDS connections alarm"
  value       = var.enable_detailed_monitoring ? aws_cloudwatch_metric_alarm.rds_database_connections[0].arn : null
}

output "rds_alerts_sns_topic_arn" {
  description = "ARN of the RDS alerts SNS topic"
  value       = var.enable_detailed_monitoring ? aws_sns_topic.rds_alerts[0].arn : null
}

# Database Connection Information
output "database_connection_string" {
  description = "PostgreSQL connection string for application"
  value       = "postgresql://${aws_db_instance.main.username}:${random_password.db_password.result}@${aws_db_instance.main.endpoint}:${aws_db_instance.main.port}/${aws_db_instance.main.db_name}"
  sensitive   = true
}

output "database_connection_details" {
  description = "Complete database connection details"
  value = {
    host     = aws_db_instance.main.address
    port     = aws_db_instance.main.port
    database = aws_db_instance.main.db_name
    username = aws_db_instance.main.username
    password = random_password.db_password.result
  }
  sensitive = true
}

# Database Maintenance Information
output "rds_maintenance_window" {
  description = "RDS maintenance window"
  value       = aws_db_instance.main.maintenance_window
}

output "rds_backup_window" {
  description = "RDS backup window"
  value       = aws_db_instance.main.backup_window
}

output "rds_backup_retention_period" {
  description = "RDS backup retention period in days"
  value       = aws_db_instance.main.backup_retention_period
}

# Database Performance Information
output "rds_instance_class" {
  description = "RDS instance class"
  value       = aws_db_instance.main.instance_class
}

output "rds_allocated_storage" {
  description = "RDS allocated storage in GB"
  value       = aws_db_instance.main.allocated_storage
}

output "rds_max_allocated_storage" {
  description = "RDS maximum allocated storage in GB"
  value       = aws_db_instance.main.max_allocated_storage
}

output "rds_performance_insights_enabled" {
  description = "Whether Performance Insights is enabled"
  value       = aws_db_instance.main.performance_insights_enabled
}

output "rds_monitoring_interval" {
  description = "Enhanced monitoring interval in seconds"
  value       = aws_db_instance.main.monitoring_interval
}

# Database Security Information
output "rds_encrypted" {
  description = "Whether RDS storage is encrypted"
  value       = aws_db_instance.main.storage_encrypted
}

output "rds_deletion_protection" {
  description = "Whether deletion protection is enabled"
  value       = aws_db_instance.main.deletion_protection
}

output "rds_publicly_accessible" {
  description = "Whether RDS is publicly accessible"
  value       = aws_db_instance.main.publicly_accessible
}

# Database Summary Output
output "database_summary" {
  description = "Database configuration summary"
  value = {
    instance_id            = aws_db_instance.main.identifier
    engine                 = aws_db_instance.main.engine
    engine_version        = aws_db_instance.main.engine_version
    instance_class        = aws_db_instance.main.instance_class
    allocated_storage_gb  = aws_db_instance.main.allocated_storage
    max_allocated_storage_gb = aws_db_instance.main.max_allocated_storage
    encrypted            = aws_db_instance.main.storage_encrypted
    multi_az             = aws_db_instance.main.multi_az
    publicly_accessible  = aws_db_instance.main.publicly_accessible
    deletion_protection  = aws_db_instance.main.deletion_protection
    performance_insights = aws_db_instance.main.performance_insights_enabled
    enhanced_monitoring  = aws_db_instance.main.monitoring_interval > 0
    backup_retention_days = aws_db_instance.main.backup_retention_period
    maintenance_window   = aws_db_instance.main.maintenance_window
    backup_window       = aws_db_instance.main.backup_window
  }
}

# Database Administration Commands
output "database_admin_commands" {
  description = "Useful database administration commands"
  value = [
    "# Connect to database",
    "psql -h ${aws_db_instance.main.address} -p ${aws_db_instance.main.port} -U ${aws_db_instance.main.username} -d ${aws_db_instance.main.db_name}",
    "",
    "# Check database status",
    "aws rds describe-db-instances --db-instance-identifier ${aws_db_instance.main.identifier}",
    "",
    "# View recent logs",
    "aws rds describe-db-log-files --db-instance-identifier ${aws_db_instance.main.identifier}",
    "",
    "# Get database metrics",
    "aws cloudwatch get-metric-data --metric-name CPUUtilization --namespace AWS/RDS --dimensions Name=DBInstanceIdentifier,Value=${aws_db_instance.main.identifier}",
    "",
    "# Create manual snapshot",
    "aws rds create-db-snapshot --db-instance-identifier ${aws_db_instance.main.identifier} --db-snapshot-identifier manual-snapshot-$(date +%Y%m%d-%H%M%S)"
  ]
}

# Redis Cache Outputs
output "redis_cluster_id" {
  description = "Redis cluster identifier"
  value       = aws_elasticache_cluster.main.cluster_id
}

output "redis_endpoint" {
  description = "Redis cluster endpoint"
  value       = aws_elasticache_cluster.main.cache_nodes[0].address
}

output "redis_port" {
  description = "Redis cluster port"
  value       = aws_elasticache_cluster.main.port
}

output "redis_arn" {
  description = "Redis cluster ARN"
  value       = aws_elasticache_cluster.main.arn
}

output "redis_subnet_group_name" {
  description = "Redis subnet group name"
  value       = var.create_elasticache_subnet_group ? aws_elasticache_subnet_group.main[0].name : null
}

output "redis_parameter_group_name" {
  description = "Redis parameter group name"
  value       = aws_elasticache_parameter_group.main.name
}

output "redis_kms_key_arn" {
  description = "KMS key ARN for Redis encryption"
  value       = var.enable_encryption ? aws_kms_key.redis[0].arn : null
}

# Redis CloudWatch Alarms Outputs
output "redis_cpu_alarm_arn" {
  description = "ARN of the Redis CPU utilization alarm"
  value       = var.enable_detailed_monitoring ? aws_cloudwatch_metric_alarm.redis_cpu[0].arn : null
}

output "redis_memory_alarm_arn" {
  description = "ARN of the Redis memory usage alarm"
  value       = var.enable_detailed_monitoring ? aws_cloudwatch_metric_alarm.redis_memory[0].arn : null
}

output "redis_connections_alarm_arn" {
  description = "ARN of the Redis connections alarm"
  value       = var.enable_detailed_monitoring ? aws_cloudwatch_metric_alarm.redis_connections[0].arn : null
}

output "redis_alerts_sns_topic_arn" {
  description = "ARN of the Redis alerts SNS topic"
  value       = var.enable_detailed_monitoring ? aws_sns_topic.redis_alerts[0].arn : null
}

# Redis Connection Information
output "redis_connection_string" {
  description = "Redis connection string for application"
  value       = "redis://${aws_elasticache_cluster.main.cache_nodes[0].address}:${aws_elasticache_cluster.main.port}"
  sensitive   = false
}

output "redis_connection_details" {
  description = "Complete Redis connection details"
  value = {
    host     = aws_elasticache_cluster.main.cache_nodes[0].address
    port     = aws_elasticache_cluster.main.port
    cluster_id = aws_elasticache_cluster.main.cluster_id
    engine   = aws_elasticache_cluster.main.engine
    engine_version = aws_elasticache_cluster.main.engine_version
  }
}

# Redis Maintenance Information
output "redis_maintenance_window" {
  description = "Redis maintenance window"
  value       = aws_elasticache_cluster.main.maintenance_window
}

output "redis_snapshot_window" {
  description = "Redis snapshot window"
  value       = aws_elasticache_cluster.main.snapshot_window
}

output "redis_snapshot_retention_limit" {
  description = "Redis snapshot retention limit in days"
  value       = aws_elasticache_cluster.main.snapshot_retention_limit
}

# Redis Performance Information
output "redis_node_type" {
  description = "Redis node type"
  value       = aws_elasticache_cluster.main.node_type
}

output "redis_num_cache_nodes" {
  description = "Number of Redis cache nodes"
  value       = aws_elasticache_cluster.main.num_cache_nodes
}

# Redis Security Information
output "redis_encrypted" {
  description = "Whether Redis is encrypted at rest"
  value       = aws_elasticache_cluster.main.at_rest_encryption_enabled
}

output "redis_transit_encrypted" {
  description = "Whether Redis is encrypted in transit"
  value       = aws_elasticache_cluster.main.transit_encryption_enabled
}

# Redis Summary Output
output "redis_summary" {
  description = "Redis cache configuration summary"
  value = {
    cluster_id            = aws_elasticache_cluster.main.cluster_id
    engine                = aws_elasticache_cluster.main.engine
    engine_version        = aws_elasticache_cluster.main.engine_version
    node_type            = aws_elasticache_cluster.main.node_type
    num_cache_nodes      = aws_elasticache_cluster.main.num_cache_nodes
    port                 = aws_elasticache_cluster.main.port
    at_rest_encryption   = aws_elasticache_cluster.main.at_rest_encryption_enabled
    transit_encryption   = aws_elasticache_cluster.main.transit_encryption_enabled
    snapshot_retention_days = aws_elasticache_cluster.main.snapshot_retention_limit
    maintenance_window   = aws_elasticache_cluster.main.maintenance_window
    snapshot_window      = aws_elasticache_cluster.main.snapshot_window
  }
}

# Redis Administration Commands
output "redis_admin_commands" {
  description = "Useful Redis administration commands"
  value = [
    "# Connect to Redis",
    "redis-cli -h ${aws_elasticache_cluster.main.cache_nodes[0].address} -p ${aws_elasticache_cluster.main.port}",
    "",
    "# Check Redis status",
    "aws elasticache describe-cache-clusters --cache-cluster-id ${aws_elasticache_cluster.main.cluster_id}",
    "",
    "# Get Redis metrics",
    "aws cloudwatch get-metric-data --metric-name CPUUtilization --namespace AWS/ElastiCache --dimensions Name=CacheClusterId,Value=${aws_elasticache_cluster.main.cluster_id}",
    "",
    "# Create manual snapshot",
    "aws elasticache create-snapshot --cache-cluster-id ${aws_elasticache_cluster.main.cluster_id} --snapshot-name manual-snapshot-$(date +%Y%m%d-%H%M%S)",
    "",
    "# Monitor Redis connections",
    "aws cloudwatch get-metric-data --metric-name CurrConnections --namespace AWS/ElastiCache --dimensions Name=CacheClusterId,Value=${aws_elasticache_cluster.main.cluster_id}",
    "",
    "# Check Redis events",
    "aws elasticache describe-events --source-identifier ${aws_elasticache_cluster.main.cluster_id} --source-type cache-cluster"
  ]
}

# Cache Strategy Output
output "cache_strategy" {
  description = "Recommended caching strategy for GroceryOptima"
  value = {
    strategy = "Multi-layer caching architecture",
    layers = [
      {
        name        = "Application Cache"
        technology  = "Redis"
        purpose     = "High-speed data caching, session storage, agent state"
        ttl         = "Varies by data type (1min - 24hrs)"
        eviction    = "volatile-lru"
      },
      {
        name        = "Database Query Cache"
        technology  = "PostgreSQL shared buffers + Redis"
        purpose     = "Query result caching, product catalog"
        ttl         = "15 minutes to 1 hour"
        eviction    = "LRU"
      },
      {
        name        = "API Response Cache"
        technology  = "Redis + CDN"
        purpose     = "API responses, static content"
        ttl         = "5 minutes to 1 hour"
        eviction    = "TTL-based"
      }
    ],
    cache_keys = [
      "product:{store_id}:{product_id}",
      "store:{store_id}:products",
      "optimization:{user_id}:{list_id}",
      "agent:{agent_id}:state",
      "session:{session_id}",
      "search:{query_hash}"
    ],
    monitoring = [
      "Cache hit ratio (>90% target)",
      "Memory usage (<80% threshold)",
      "Connection count monitoring",
      "Response time tracking"
    ]
  }
}

# OpenSearch Outputs
output "opensearch_domain_name" {
  description = "OpenSearch domain name"
  value       = aws_opensearch_domain.main.domain_name
}

output "opensearch_endpoint" {
  description = "OpenSearch domain endpoint"
  value       = aws_opensearch_domain.main.endpoint
}

output "opensearch_dashboard_endpoint" {
  description = "OpenSearch Dashboards endpoint"
  value       = aws_opensearch_domain.main.kibana_endpoint
}

output "opensearch_arn" {
  description = "OpenSearch domain ARN"
  value       = aws_opensearch_domain.main.arn
}

output "opensearch_domain_id" {
  description = "OpenSearch domain ID"
  value       = aws_opensearch_domain.main.domain_id
}

output "opensearch_kms_key_arn" {
  description = "KMS key ARN for OpenSearch encryption"
  value       = var.enable_encryption ? aws_kms_key.opensearch[0].arn : null
}

# OpenSearch CloudWatch Alarms Outputs
output "opensearch_cpu_alarm_arn" {
  description = "ARN of the OpenSearch CPU utilization alarm"
  value       = var.enable_detailed_monitoring ? aws_cloudwatch_metric_alarm.opensearch_cpu[0].arn : null
}

output "opensearch_storage_alarm_arn" {
  description = "ARN of the OpenSearch storage space alarm"
  value       = var.enable_detailed_monitoring ? aws_cloudwatch_metric_alarm.opensearch_free_storage[0].arn : null
}

output "opensearch_red_status_alarm_arn" {
  description = "ARN of the OpenSearch cluster red status alarm"
  value       = var.enable_detailed_monitoring ? aws_cloudwatch_metric_alarm.opensearch_cluster_status_red[0].arn : null
}

output "opensearch_alerts_sns_topic_arn" {
  description = "ARN of the OpenSearch alerts SNS topic"
  value       = var.enable_detailed_monitoring ? aws_sns_topic.opensearch_alerts[0].arn : null
}

output "opensearch_log_group_name" {
  description = "Name of the CloudWatch log group for OpenSearch"
  value       = var.enable_detailed_monitoring ? aws_cloudwatch_log_group.opensearch[0].name : null
}

# OpenSearch Connection Information
output "opensearch_connection_details" {
  description = "Complete OpenSearch connection details"
  value = {
    endpoint            = aws_opensearch_domain.main.endpoint
    dashboard_endpoint  = aws_opensearch_domain.main.kibana_endpoint
    domain_name         = aws_opensearch_domain.main.domain_name
    engine_version      = aws_opensearch_domain.main.engine_version
    instance_type       = aws_opensearch_domain.main.cluster_config[0].instance_type
    instance_count      = aws_opensearch_domain.main.cluster_config[0].instance_count
    master_enabled      = aws_opensearch_domain.main.cluster_config[0].dedicated_master_enabled
  }
}

# OpenSearch Performance Information
output "opensearch_instance_type" {
  description = "OpenSearch instance type"
  value       = aws_opensearch_domain.main.cluster_config[0].instance_type
}

output "opensearch_instance_count" {
  description = "Number of OpenSearch instances"
  value       = aws_opensearch_domain.main.cluster_config[0].instance_count
}

output "opensearch_ebs_volume_size" {
  description = "EBS volume size for OpenSearch in GB"
  value       = aws_opensearch_domain.main.ebs_options[0].volume_size
}

output "opensearch_volume_type" {
  description = "EBS volume type for OpenSearch"
  value       = aws_opensearch_domain.main.ebs_options[0].volume_type
}

# OpenSearch Security Information
output "opensearch_encrypted" {
  description = "Whether OpenSearch is encrypted at rest"
  value       = aws_opensearch_domain.main.encrypt_at_rest[0].enabled
}

output "opensearch_node_to_node_encrypted" {
  description = "Whether OpenSearch node-to-node encryption is enabled"
  value       = aws_opensearch_domain.main.node_to_node_encryption[0].enabled
}

output "opensearch_https_enforced" {
  description = "Whether HTTPS is enforced for OpenSearch"
  value       = aws_opensearch_domain.main.domain_endpoint_options[0].enforce_https
}

# OpenSearch Summary Output
output "opensearch_summary" {
  description = "OpenSearch configuration summary"
  value = {
    domain_name         = aws_opensearch_domain.main.domain_name
    engine_version      = aws_opensearch_domain.main.engine_version
    instance_type       = aws_opensearch_domain.main.cluster_config[0].instance_type
    instance_count      = aws_opensearch_domain.main.cluster_config[0].instance_count
    ebs_volume_size_gb  = aws_opensearch_domain.main.ebs_options[0].volume_size
    ebs_volume_type     = aws_opensearch_domain.main.ebs_options[0].volume_type
    dedicated_master    = aws_opensearch_domain.main.cluster_config[0].dedicated_master_enabled
    zone_awareness      = aws_opensearch_domain.main.cluster_config[0].zone_awareness_enabled
    encrypt_at_rest     = aws_opensearch_domain.main.encrypt_at_rest[0].enabled
    node_encryption     = aws_opensearch_domain.main.node_to_node_encryption[0].enabled
    https_enforced      = aws_opensearch_domain.main.domain_endpoint_options[0].enforce_https
    advanced_security   = aws_opensearch_domain.main.advanced_security_options[0].enabled
    auto_tune_enabled   = aws_opensearch_domain.main.auto_tune_options[0].desired_state == "ENABLED"
  }
}

# OpenSearch Administration Commands
output "opensearch_admin_commands" {
  description = "Useful OpenSearch administration commands"
  value = [
    "# Connect to OpenSearch",
    "curl -X GET \"${aws_opensearch_domain.main.endpoint}/_cluster/health?pretty\"",
    "",
    "# Get cluster stats",
    "curl -X GET \"${aws_opensearch_domain.main.endpoint}/_cluster/stats?pretty\"",
    "",
    "# List indices",
    "curl -X GET \"${aws_opensearch_domain.main.endpoint}/_cat/indices?v\"",
    "",
    "# Get OpenSearch metrics",
    "aws cloudwatch get-metric-data --metric-name CPUUtilization --namespace AWS/ES --dimensions Name=DomainName,Value=${aws_opensearch_domain.main.domain_name} Name=ClientId,Value=${data.aws_caller_identity.current.account_id}",
    "",
    "# Check cluster status",
    "aws opensearch describe-domains --domain-names ${aws_opensearch_domain.main.domain_name}",
    "",
    "# Access OpenSearch Dashboards",
    "echo \"OpenSearch Dashboards: ${aws_opensearch_domain.main.kibana_endpoint}\"",
    "",
    "# Create snapshot repository (for backups)",
    "curl -X PUT \"${aws_opensearch_domain.main.endpoint}/_snapshot/my-repository\" -H 'Content-Type: application/json' -d '{\"type\": \"s3\", \"settings\": {\"bucket\": \"groceryoptima-opensearch-backups\", \"region\": \"${var.aws_region}\"}}'"
  ]
}

# Search Strategy Output
output "search_strategy" {
  description = "Recommended search strategy for GroceryOptima"
  value = {
    strategy = "Multi-index search architecture with vector and text capabilities",
    indices = [
      {
        name        = "products"
        purpose     = "Product catalog with vector embeddings for semantic search"
        mappings    = ["product_id", "name", "description", "category", "price", "store_id", "vector_embedding"]
        refresh_interval = "5s"
      },
      {
        name        = "stores"
        purpose     = "Store information and location data"
        mappings    = ["store_id", "name", "location", "address", "services", "operating_hours"]
        refresh_interval = "30s"
      },
      {
        name        = "optimizations"
        purpose     = "Shopping optimization results and recommendations"
        mappings    = ["optimization_id", "user_id", "list_id", "recommendations", "created_at"]
        refresh_interval = "10s"
      },
      {
        name        = "user_behavior"
        purpose     = "User search patterns and preferences for personalization"
        mappings    = ["user_id", "search_queries", "clicks", "purchases", "preferences"]
        refresh_interval = "60s"
      }
    ],
    search_features = [
      "Semantic search using vector similarity",
      "Text-based fuzzy matching",
      "Geospatial search for store locations",
      "Personalized search ranking",
      "Real-time indexing for fresh data",
      "Multi-language support for product names",
      "Category-based filtering and faceting",
      "Price range and availability filtering"
    ],
    performance_targets = [
      "Search response time < 100ms for simple queries",
      "Search response time < 500ms for complex queries",
      "Index refresh lag < 30 seconds",
      "99.9% search availability",
      "Support for 10,000+ concurrent users"
    ],
    monitoring = [
      "Search query latency and throughput",
      "Index size and growth rate",
      "Cache hit ratios for search queries",
      "Error rates and failed queries",
      "Indexing performance metrics"
    ]
  }
}

# API Gateway Outputs
output "api_gateway_id" {
  description = "REST API Gateway ID"
  value       = var.create_api_gateway ? aws_api_gateway_rest_api.main[0].id : null
}

output "api_gateway_endpoint" {
  description = "REST API Gateway endpoint"
  value       = var.create_api_gateway ? "https://${aws_api_gateway_rest_api.main[0].id}.execute-api.${var.aws_region}.amazonaws.com/${var.environment}" : null
}

output "websocket_api_id" {
  description = "WebSocket API Gateway ID"
  value       = var.create_websocket_api ? aws_apigatewayv2_api.websocket[0].id : null
}

output "websocket_api_endpoint" {
  description = "WebSocket API Gateway endpoint"
  value       = var.create_websocket_api ? aws_apigatewayv2_api.websocket[0].api_endpoint : null
}

output "api_gateway_custom_domain" {
  description = "Custom domain name for REST API"
  value       = var.create_custom_domain ? aws_api_gateway_domain_name.main[0].domain_name : null
}

output "websocket_custom_domain" {
  description = "Custom domain name for WebSocket API"
  value       = var.create_custom_domain ? aws_apigatewayv2_domain_name.websocket[0].domain_name : null
}

output "cognito_user_pool_id" {
  description = "Cognito User Pool ID"
  value       = var.create_cognito_authorizer ? aws_cognito_user_pool.main[0].id : null
}

output "cognito_user_pool_arn" {
  description = "Cognito User Pool ARN"
  value       = var.create_cognito_authorizer ? aws_cognito_user_pool.main[0].arn : null
}

output "api_gateway_usage_plan_id" {
  description = "API Gateway Usage Plan ID"
  value       = var.create_api_gateway ? aws_api_gateway_usage_plan.main[0].id : null
}

output "api_key_value" {
  description = "API Gateway API Key value"
  value       = var.create_api_gateway && var.create_api_key ? aws_api_gateway_api_key.main[0].value : null
  sensitive   = true
}

# API Gateway CloudWatch Alarms Outputs
output "api_5xx_errors_alarm_arn" {
  description = "ARN of the API Gateway 5XX errors alarm"
  value       = var.enable_detailed_monitoring && var.create_api_gateway ? aws_cloudwatch_metric_alarm.api_gateway_5xx_errors[0].arn : null
}

output "api_latency_alarm_arn" {
  description = "ARN of the API Gateway latency alarm"
  value       = var.enable_detailed_monitoring && var.create_api_gateway ? aws_cloudwatch_metric_alarm.api_gateway_latency[0].arn : null
}

output "api_alerts_sns_topic_arn" {
  description = "ARN of the API Gateway alerts SNS topic"
  value       = var.enable_detailed_monitoring && var.create_api_gateway ? aws_sns_topic.api_alerts[0].arn : null
}

output "api_gateway_log_group_name" {
  description = "Name of the CloudWatch log group for API Gateway"
  value       = var.enable_detailed_monitoring && (var.create_api_gateway || var.create_websocket_api) ? aws_cloudwatch_log_group.api_gateway[0].name : null
}

# API Gateway Connection Information
output "api_endpoints" {
  description = "Complete API Gateway endpoint information"
  value = {
    rest_api = {
      id          = var.create_api_gateway ? aws_api_gateway_rest_api.main[0].id : null
      endpoint    = var.create_api_gateway ? "https://${aws_api_gateway_rest_api.main[0].id}.execute-api.${var.aws_region}.amazonaws.com/${var.environment}" : null
      custom_domain = var.create_custom_domain ? aws_api_gateway_domain_name.main[0].domain_name : null
      resources   = var.create_api_gateway ? [
        "/shopping/lists",
        "/shopping/optimizations",
        "/agents"
      ] : []
    }
    websocket_api = {
      id          = var.create_websocket_api ? aws_apigatewayv2_api.websocket[0].id : null
      endpoint    = var.create_websocket_api ? aws_apigatewayv2_api.websocket[0].api_endpoint : null
      custom_domain = var.create_custom_domain ? aws_apigatewayv2_domain_name.websocket[0].domain_name : null
      routes      = var.create_websocket_api ? ["$connect", "$disconnect", "$default"] : []
    }
  }
}

# API Gateway Performance Information
output "api_gateway_throttle_settings" {
  description = "API Gateway throttle settings"
  value = {
    rate_limit  = var.api_throttle_rate_limit
    burst_limit = var.api_throttle_burst_limit
  }
}

output "api_gateway_quota_settings" {
  description = "API Gateway quota settings"
  value = {
    limit  = var.api_quota_limit
    period = var.api_quota_period
    offset = var.api_quota_offset
  }
}

# API Gateway Security Information
output "api_gateway_authentication" {
  description = "API Gateway authentication configuration"
  value = {
    cognito_enabled = var.create_cognito_authorizer
    user_pool_id    = var.create_cognito_authorizer ? aws_cognito_user_pool.main[0].id : null
    api_key_enabled = var.create_api_key
    vpc_link_enabled = var.create_vpc_link
  }
}

# API Gateway Summary Output
output "api_gateway_summary" {
  description = "API Gateway configuration summary"
  value = {
    rest_api = {
      created         = var.create_api_gateway
      id              = var.create_api_gateway ? aws_api_gateway_rest_api.main[0].id : null
      name            = var.create_api_gateway ? aws_api_gateway_rest_api.main[0].name : null
      endpoint_type   = var.create_api_gateway ? aws_api_gateway_rest_api.main[0].endpoint_configuration[0].types[0] : null
      custom_domain   = var.create_custom_domain
      authorizer      = var.create_cognito_authorizer ? "Cognito User Pool" : "None"
      usage_plan      = var.create_api_gateway
      api_key         = var.create_api_key
    }
    websocket_api = {
      created         = var.create_websocket_api
      id              = var.create_websocket_api ? aws_apigatewayv2_api.websocket[0].id : null
      name            = var.create_websocket_api ? aws_apigatewayv2_api.websocket[0].name : null
      protocol        = var.create_websocket_api ? aws_apigatewayv2_api.websocket[0].protocol_type : null
      custom_domain   = var.create_custom_domain
      authorizer      = var.create_cognito_authorizer ? "AWS IAM" : "None"
    }
    security = {
      encryption      = "TLS 1.2+ enforced"
      authentication  = var.create_cognito_authorizer ? "Cognito" : "None"
      authorization   = "IAM roles and policies"
      throttling      = "Rate and burst limits configured"
      quotas          = "Monthly usage limits"
      logging         = var.enable_detailed_monitoring
      monitoring      = var.enable_detailed_monitoring
    }
    performance = {
      rate_limit      = var.api_throttle_rate_limit
      burst_limit     = var.api_throttle_burst_limit
      quota_limit     = var.api_quota_limit
      quota_period    = var.api_quota_period
    }
  }
}

# API Gateway Administration Commands
output "api_gateway_admin_commands" {
  description = "Useful API Gateway administration commands"
  value = [
    "# Get REST API information",
    var.create_api_gateway ? "aws apigateway get-rest-api --rest-api-id ${aws_api_gateway_rest_api.main[0].id}" : "echo 'REST API not created'",
    "",
    "# Get WebSocket API information",
    var.create_websocket_api ? "aws apigatewayv2 get-api --api-id ${aws_apigatewayv2_api.websocket[0].id}" : "echo 'WebSocket API not created'",
    "",
    "# Get API Gateway metrics",
    "aws cloudwatch get-metric-data --metric-name Count --namespace AWS/ApiGateway --dimensions Name=ApiName,Value=groceryoptima-api-${var.environment}",
    "",
    "# Get WebSocket connections",
    "aws cloudwatch get-metric-data --metric-name ConnectCount --namespace AWS/ApiGateway --dimensions Name=ApiId,Value=${var.create_websocket_api ? aws_apigatewayv2_api.websocket[0].id : 'not-created'}",
    "",
    "# Deploy new API Gateway stage",
    var.create_api_gateway ? "aws apigateway create-deployment --rest-api-id ${aws_api_gateway_rest_api.main[0].id} --stage-name prod --description 'Production deployment'" : "echo 'REST API not created'",
    "",
    "# Get usage plans",
    var.create_api_gateway ? "aws apigateway get-usage-plans" : "echo 'API Gateway not created'",
    "",
    "# Test WebSocket connection",
    var.create_websocket_api ? "wscat -c ${aws_apigatewayv2_api.websocket[0].api_endpoint}/${var.environment}" : "echo 'WebSocket API not created'"
  ]
}

# API Integration Strategy Output
output "api_integration_strategy" {
  description = "Recommended API integration strategy for GroceryOptima"
  value = {
    architecture = "Dual API Gateway architecture with REST and WebSocket support",
    rest_api_endpoints = [
      {
        path        = "/shopping/lists"
        methods     = ["GET", "POST", "PUT", "DELETE"]
        purpose     = "Shopping list CRUD operations"
        integration = "HTTP proxy to backend services"
        auth        = var.create_cognito_authorizer ? "Cognito" : "IAM"
      },
      {
        path        = "/shopping/optimizations"
        methods     = ["POST"]
        purpose     = "Shopping trip optimization"
        integration = "HTTP proxy to agent services"
        auth        = var.create_cognito_authorizer ? "Cognito" : "IAM"
      },
      {
        path        = "/agents"
        methods     = ["GET"]
        purpose     = "Agent status and health"
        integration = "HTTP proxy to agent registry"
        auth        = "IAM"
      },
      {
        path        = "/search"
        methods     = ["GET", "POST"]
        purpose     = "Product and catalog search"
        integration = "HTTP proxy to OpenSearch"
        auth        = var.create_cognito_authorizer ? "Cognito" : "None"
      }
    ],
    websocket_routes = [
      {
        route       = "$connect"
        purpose     = "Establish WebSocket connection for real-time agent communication"
        auth        = var.create_cognito_authorizer ? "AWS IAM" : "None"
        integration = "HTTP proxy to connection management service"
      },
      {
        route       = "$disconnect"
        purpose     = "Handle WebSocket disconnection and cleanup"
        auth        = "None"
        integration = "HTTP proxy to connection management service"
      },
      {
        route       = "$default"
        purpose     = "Handle agent messages and real-time updates"
        auth        = "None"
        integration = "HTTP proxy to agent message handler"
      },
      {
        route       = "optimize"
        purpose     = "Real-time shopping optimization requests"
        auth        = var.create_cognito_authorizer ? "AWS IAM" : "None"
        integration = "HTTP proxy to optimization agent"
      },
      {
        route       = "search"
        purpose     = "Real-time product search"
        auth        = var.create_cognito_authorizer ? "AWS IAM" : "None"
        integration = "HTTP proxy to search agent"
      }
    ],
    security_features = [
      "Cognito User Pool authentication for user endpoints",
      "AWS IAM authorization for service-to-service communication",
      "API Gateway resource policies for IP-based access control",
      "Usage plans and throttling for rate limiting",
      "API keys for external integrations",
      "TLS 1.2+ encryption for all connections",
      "Comprehensive CloudWatch logging and monitoring"
    ],
    performance_optimizations = [
      "Regional API Gateway for low-latency responses",
      "Edge-optimized endpoints for global distribution",
      "API caching for frequently accessed data",
      "Request/response transformation for optimal data flow",
      "Connection pooling for backend services",
      "Payload compression for reduced bandwidth"
    ],
    monitoring_and_observability = [
      "CloudWatch metrics for request count, latency, and errors",
      "X-Ray tracing for request tracing and debugging",
      "Custom metrics for business logic monitoring",
      "Real-time dashboards for operational visibility",
      "Alerting for performance degradation and errors",
      "Log aggregation for centralized troubleshooting"
    ],
    scalability_features = [
      "Auto-scaling based on request patterns",
      "Multi-region deployment support",
      "API Gateway stages for environment management",
      "Version management for API evolution",
      "Request validation and transformation",
      "Integration with WAF for security"
    ]
  }
}

# EKS Outputs
output "eks_cluster_name" {
  description = "Name of the EKS cluster"
  value       = var.create_eks_cluster ? aws_eks_cluster.main[0].name : null
}

output "eks_cluster_endpoint" {
  description = "EKS cluster endpoint"
  value       = var.create_eks_cluster ? aws_eks_cluster.main[0].endpoint : null
}

output "eks_cluster_arn" {
  description = "EKS cluster ARN"
  value       = var.create_eks_cluster ? aws_eks_cluster.main[0].arn : null
}

output "eks_cluster_version" {
  description = "EKS cluster Kubernetes version"
  value       = var.create_eks_cluster ? aws_eks_cluster.main[0].version : null
}

output "eks_cluster_security_group_id" {
  description = "Security group ID for EKS cluster"
  value       = var.create_eks_cluster ? aws_eks_cluster.main[0].vpc_config[0].cluster_security_group_id : null
}

output "eks_node_group_name" {
  description = "Name of the EKS node group"
  value       = var.create_eks_cluster ? aws_eks_node_group.main[0].node_group_name : null
}

output "eks_node_group_arn" {
  description = "ARN of the EKS node group"
  value       = var.create_eks_cluster ? aws_eks_node_group.main[0].arn : null
}

output "eks_cluster_iam_role_arn" {
  description = "ARN of the EKS cluster IAM role"
  value       = var.create_eks_cluster ? aws_iam_role.eks_cluster[0].arn : null
}

output "eks_node_group_iam_role_arn" {
  description = "ARN of the EKS node group IAM role"
  value       = var.create_eks_cluster ? aws_iam_role.eks_node_group[0].arn : null
}

output "eks_kms_key_arn" {
  description = "KMS key ARN for EKS encryption"
  value       = var.create_eks_cluster && var.enable_encryption ? aws_kms_key.eks[0].arn : null
}

# EKS CloudWatch Alarms Outputs
output "eks_cpu_alarm_arn" {
  description = "ARN of the EKS CPU utilization alarm"
  value       = var.enable_detailed_monitoring && var.create_eks_cluster ? aws_cloudwatch_metric_alarm.eks_cpu[0].arn : null
}

output "eks_memory_alarm_arn" {
  description = "ARN of the EKS memory utilization alarm"
  value       = var.enable_detailed_monitoring && var.create_eks_cluster ? aws_cloudwatch_metric_alarm.eks_memory[0].arn : null
}

output "eks_failed_nodes_alarm_arn" {
  description = "ARN of the EKS failed nodes alarm"
  value       = var.enable_detailed_monitoring && var.create_eks_cluster ? aws_cloudwatch_metric_alarm.eks_cluster_failed_nodes[0].arn : null
}

output "eks_alerts_sns_topic_arn" {
  description = "ARN of the EKS alerts SNS topic"
  value       = var.enable_detailed_monitoring && var.create_eks_cluster ? aws_sns_topic.eks_alerts[0].arn : null
}

# EKS Configuration Information
output "eks_cluster_details" {
  description = "Complete EKS cluster configuration details"
  value = {
    cluster = {
      name          = var.create_eks_cluster ? aws_eks_cluster.main[0].name : null
      version       = var.create_eks_cluster ? aws_eks_cluster.main[0].version : null
      endpoint      = var.create_eks_cluster ? aws_eks_cluster.main[0].endpoint : null
      status        = var.create_eks_cluster ? aws_eks_cluster.main[0].status : null
      platform_version = var.create_eks_cluster ? aws_eks_cluster.main[0].platform_version : null
    }
    networking = {
      service_ipv4_cidr = var.create_eks_cluster ? aws_eks_cluster.main[0].kubernetes_network_config[0].service_ipv4_cidr : null
      ip_family         = var.create_eks_cluster ? aws_eks_cluster.main[0].kubernetes_network_config[0].ip_family : null
      vpc_id           = var.create_eks_cluster ? aws_eks_cluster.main[0].vpc_config[0].vpc_id : null
      subnet_ids       = var.create_eks_cluster ? aws_eks_cluster.main[0].vpc_config[0].subnet_ids : []
      security_groups  = var.create_eks_cluster ? aws_eks_cluster.main[0].vpc_config[0].security_group_ids : []
    }
    node_group = {
      name            = var.create_eks_cluster ? aws_eks_node_group.main[0].node_group_name : null
      instance_types  = var.create_eks_cluster ? aws_eks_node_group.main[0].instance_types : []
      capacity_type   = var.create_eks_cluster ? aws_eks_node_group.main[0].capacity_type : null
      desired_size    = var.create_eks_cluster ? aws_eks_node_group.main[0].scaling_config[0].desired_size : null
      min_size        = var.create_eks_cluster ? aws_eks_node_group.main[0].scaling_config[0].min_size : null
      max_size        = var.create_eks_cluster ? aws_eks_node_group.main[0].scaling_config[0].max_size : null
      disk_size       = var.create_eks_cluster ? aws_eks_node_group.main[0].disk_size : null
    }
    addons = {
      vpc_cni_enabled      = var.create_eks_cluster && var.enable_eks_addons
      coredns_enabled      = var.create_eks_cluster && var.enable_eks_addons
      kube_proxy_enabled   = var.create_eks_cluster && var.enable_eks_addons
      ebs_csi_enabled      = var.create_eks_cluster && var.enable_eks_addons && var.enable_ebs_csi_driver
    }
    security = {
      encryption_enabled   = var.create_eks_cluster && var.enable_encryption
      endpoint_public      = var.create_eks_cluster ? aws_eks_cluster.main[0].vpc_config[0].endpoint_public_access : null
      endpoint_private     = var.create_eks_cluster ? aws_eks_cluster.main[0].vpc_config[0].endpoint_private_access : null
      logging_enabled      = var.create_eks_cluster ? length(aws_eks_cluster.main[0].enabled_cluster_log_types) > 0 : null
    }
  }
}

# EKS Administration Commands
output "eks_admin_commands" {
  description = "Useful EKS administration commands"
  value = [
    "# Get EKS cluster information",
    var.create_eks_cluster ? "aws eks describe-cluster --name ${aws_eks_cluster.main[0].name}" : "echo 'EKS cluster not created'",
    "",
    "# Update kubeconfig for EKS cluster",
    var.create_eks_cluster ? "aws eks update-kubeconfig --region ${var.aws_region} --name ${aws_eks_cluster.main[0].name}" : "echo 'EKS cluster not created'",
    "",
    "# List EKS node groups",
    var.create_eks_cluster ? "aws eks list-nodegroups --cluster-name ${aws_eks_cluster.main[0].name}" : "echo 'EKS cluster not created'",
    "",
    "# Get EKS cluster metrics",
    "aws cloudwatch get-metric-data --metric-name CPUUtilization --namespace AWS/EC2 --dimensions Name=ClusterName,Value=${var.eks_cluster_name}",
    "",
    "# Scale EKS node group",
    var.create_eks_cluster ? "aws eks update-nodegroup-config --cluster-name ${aws_eks_cluster.main[0].name} --nodegroup-name ${aws_eks_node_group.main[0].node_group_name} --scaling-config minSize=2,maxSize=5,desiredSize=3" : "echo 'EKS cluster not created'",
    "",
    "# Get EKS cluster logs",
    var.create_eks_cluster ? "aws logs describe-log-groups --log-group-name-prefix /aws/eks/${aws_eks_cluster.main[0].name}" : "echo 'EKS cluster not created'",
    "",
    "# List EKS managed add-ons",
    var.create_eks_cluster ? "aws eks list-addons --cluster-name ${aws_eks_cluster.main[0].name}" : "echo 'EKS cluster not created'",
    "",
    "# Update EKS cluster version",
    var.create_eks_cluster ? "aws eks update-cluster-version --name ${aws_eks_cluster.main[0].name} --version 1.29" : "echo 'EKS cluster not created'"
  ]
}

# Kubernetes Deployment Strategy Output
output "kubernetes_deployment_strategy" {
  description = "Recommended Kubernetes deployment strategy for GroceryOptima"
  value = {
    architecture = "Microservices architecture on EKS with managed node groups",
    namespaces = [
      {
        name        = "groceryoptima-system"
        purpose     = "Core system services (API Gateway, authentication)"
        components  = ["api-gateway", "auth-service", "config-service"]
        resources   = "CPU: 1-4 cores, Memory: 2-8GB per pod"
      },
      {
        name        = "groceryoptima-agents"
        purpose     = "MCP agents for shopping optimization"
        components  = ["item-parser", "catalog-matching", "price-availability", "routing-cost", "multi-store-optimization", "store-integration", "orchestration"]
        resources   = "CPU: 0.5-2 cores, Memory: 1-4GB per pod"
        scaling     = "Horizontal Pod Autoscaler based on CPU/memory"
      },
      {
        name        = "groceryoptima-data"
        purpose     = "Data processing and storage services"
        components  = ["search-service", "cache-service", "database-proxy"]
        resources   = "CPU: 2-8 cores, Memory: 4-16GB per pod"
        persistence = "EBS CSI driver for persistent volumes"
      },
      {
        name        = "groceryoptima-monitoring"
        purpose     = "Monitoring, logging, and observability"
        components  = ["prometheus", "grafana", "fluent-bit", "jaeger"]
        resources   = "CPU: 1-4 cores, Memory: 2-8GB per pod"
      }
    ],
    deployment_patterns = [
      {
        pattern     = "Rolling Deployment"
        purpose     = "Zero-downtime updates for stateless services"
        services    = ["API Gateway", "WebSocket service", "Search service"]
        strategy    = "maxUnavailable: 25%, maxSurge: 25%"
      },
      {
        pattern     = "Blue-Green Deployment"
        purpose     = "Safe deployment for stateful services"
        services    = ["Database services", "Agent orchestration"]
        strategy    = "Separate blue/green namespaces with traffic switching"
      },
      {
        pattern     = "Canary Deployment"
        purpose     = "Gradual rollout with traffic splitting"
        services    = ["New agent versions", "Experimental features"]
        strategy    = "10% traffic to canary, gradual increase"
      }
    ],
    networking = [
      {
        component   = "AWS Load Balancer Controller"
        purpose     = "Kubernetes ingress and load balancing"
        configuration = "ALB for public traffic, NLB for internal services"
      },
      {
        component   = "Calico/VPC CNI"
        purpose     = "Pod networking and network policies"
        configuration = "VPC-native networking with security groups"
      },
      {
        component   = "ExternalDNS"
        purpose     = "DNS management for Kubernetes services"
        configuration = "Route 53 integration for automatic DNS updates"
      },
      {
        component   = "AWS Certificate Manager"
        purpose     = "TLS certificate management"
        configuration = "Automatic certificate provisioning and renewal"
      }
    ],
    storage = [
      {
        type        = "EBS CSI Driver"
        purpose     = "Persistent storage for stateful applications"
        use_cases   = ["Database storage", "Log aggregation", "File uploads"]
        configuration = "gp3 volumes with encryption and backup"
      },
      {
        type        = "EFS CSI Driver"
        purpose     = "Shared file storage across pods"
        use_cases   = ["Shared configuration", "Model artifacts", "User uploads"]
        configuration = "Multi-AZ with automatic provisioning"
      },
      {
        type        = "FSx for Lustre"
        purpose     = "High-performance file storage"
        use_cases   = ["ML model training", "Large dataset processing"]
        configuration = "On-demand provisioning with data compression"
      }
    ],
    security = [
      {
        component   = "IAM Roles for Service Accounts (IRSA)"
        purpose     = "Fine-grained AWS permissions for Kubernetes pods"
        configuration = "Service account annotations for automatic IAM role assumption"
      },
      {
        component   = "AWS Secrets Manager CSI Driver"
        purpose     = "Secure secrets management for applications"
        configuration = "Native Kubernetes secrets integration with automatic rotation"
      },
      {
        component   = "Network Policies"
        purpose     = "Traffic control between pods and namespaces"
        configuration = "Calico network policies with micro-segmentation"
      },
      {
        component   = "Container Security"
        purpose     = "Vulnerability scanning and runtime protection"
        configuration = "Amazon ECR image scanning and runtime monitoring"
      }
    ],
    monitoring_and_observability = [
      {
        component   = "Amazon CloudWatch Container Insights"
        purpose     = "Kubernetes cluster and pod monitoring"
        configuration = "Automatic metric collection and alerting"
      },
      {
        component   = "AWS X-Ray"
        purpose     = "Distributed tracing for microservices"
        configuration = "Automatic instrumentation with Jaeger integration"
      },
      {
        component   = "Amazon Managed Service for Prometheus"
        purpose     = "Metrics collection and alerting"
        configuration = "Prometheus-compatible metrics with Grafana dashboards"
      },
      {
        component   = "Fluent Bit + Amazon OpenSearch"
        purpose     = "Centralized logging and log analytics"
        configuration = "Structured logging with Kibana dashboards"
      }
    ],
    scalability_and_performance = [
      {
        component   = "Horizontal Pod Autoscaler (HPA)"
        purpose     = "Automatic scaling based on CPU/memory metrics"
        configuration = "Target CPU: 70%, Memory: 80%, Min/Max replicas configured"
      },
      {
        component   = "Vertical Pod Autoscaler (VPA)"
        purpose     = "Automatic resource optimization"
        configuration = "Recommendations for CPU and memory limits"
      },
      {
        component   = "Cluster Autoscaler"
        purpose     = "Automatic node scaling based on pod requirements"
        configuration = "Scale up/down based on unschedulable pods"
      },
      {
        component   = "Node Affinity and Anti-Affinity"
        purpose     = "Workload distribution and high availability"
        configuration = "Spread workloads across availability zones"
      }
    ],
    disaster_recovery = [
      {
        component   = "Velero"
        purpose     = "Kubernetes backup and restore"
        configuration = "Scheduled backups to S3 with disaster recovery testing"
      },
      {
        component   = "Multi-region Deployment"
        purpose     = "Cross-region high availability"
        configuration = "Active-active or active-passive configuration"
      },
      {
        component   = "GitOps with ArgoCD"
        purpose     = "Automated deployment and recovery"
        configuration = "Infrastructure as Code with automated reconciliation"
      }
    ]
  }
}

# Cognito Outputs
output "cognito_user_pool_id" {
  description = "ID of the Cognito User Pool"
  value       = var.create_cognito_user_pool ? aws_cognito_user_pool.main[0].id : null
}

output "cognito_user_pool_arn" {
  description = "ARN of the Cognito User Pool"
  value       = var.create_cognito_user_pool ? aws_cognito_user_pool.main[0].arn : null
}

output "cognito_user_pool_endpoint" {
  description = "Endpoint of the Cognito User Pool"
  value       = var.create_cognito_user_pool ? aws_cognito_user_pool.main[0].endpoint : null
}

output "cognito_user_pool_client_id" {
  description = "ID of the Cognito User Pool Client"
  value       = var.create_cognito_user_pool ? aws_cognito_user_pool_client.main[0].id : null
}

output "cognito_user_pool_client_secret" {
  description = "Secret of the Cognito User Pool Client (if generated)"
  value       = var.create_cognito_user_pool && var.cognito_client_generate_secret ? aws_cognito_user_pool_client.main[0].client_secret : null
  sensitive   = true
}

output "cognito_identity_pool_id" {
  description = "ID of the Cognito Identity Pool"
  value       = var.create_cognito_identity_pool ? aws_cognito_identity_pool.main[0].id : null
}

output "cognito_resource_server_identifier" {
  description = "Identifier of the Cognito Resource Server"
  value       = var.create_cognito_resource_server ? aws_cognito_resource_server.main[0].identifier : null
}

output "cognito_resource_server_scopes" {
  description = "Scopes defined for the Cognito Resource Server"
  value       = var.create_cognito_resource_server ? aws_cognito_resource_server.main[0].scope_identifiers : null
}

output "cognito_hosted_ui_url" {
  description = "URL for Cognito Hosted UI"
  value       = var.create_cognito_user_pool && var.cognito_create_domain ? "https://${aws_cognito_user_pool_domain.main[0].domain}.auth.${var.aws_region}.amazoncognito.com" : null
}

output "cognito_authentication_flows" {
  description = "Supported authentication flows"
  value = {
    user_password_auth = var.create_cognito_user_pool && contains(var.cognito_explicit_auth_flows, "ALLOW_USER_PASSWORD_AUTH")
    refresh_token_auth = var.create_cognito_user_pool && contains(var.cognito_explicit_auth_flows, "ALLOW_REFRESH_TOKEN_AUTH")
    srp_auth          = var.create_cognito_user_pool && contains(var.cognito_explicit_auth_flows, "ALLOW_USER_SRP_AUTH")
    admin_auth        = var.create_cognito_user_pool && contains(var.cognito_explicit_auth_flows, "ALLOW_ADMIN_USER_PASSWORD_AUTH")
    custom_auth       = var.create_cognito_user_pool && contains(var.cognito_explicit_auth_flows, "ALLOW_CUSTOM_AUTH")
  }
}

output "cognito_oauth_configuration" {
  description = "OAuth configuration for Cognito"
  value = {
    authorization_endpoint = var.create_cognito_user_pool && var.cognito_create_domain ? "https://${aws_cognito_user_pool_domain.main[0].domain}.auth.${var.aws_region}.amazoncognito.com/oauth2/authorize" : null
    token_endpoint         = var.create_cognito_user_pool && var.cognito_create_domain ? "https://${aws_cognito_user_pool_domain.main[0].domain}.auth.${var.aws_region}.amazoncognito.com/oauth2/token" : null
    userinfo_endpoint      = var.create_cognito_user_pool && var.cognito_create_domain ? "https://${aws_cognito_user_pool_domain.main[0].domain}.auth.${var.aws_region}.amazoncognito.com/oauth2/userInfo" : null
    revocation_endpoint    = var.create_cognito_user_pool && var.cognito_create_domain ? "https://${aws_cognito_user_pool_domain.main[0].domain}.auth.${var.aws_region}.amazoncognito.com/oauth2/revoke" : null
    jwks_uri              = var.create_cognito_user_pool ? "https://cognito-idp.${var.aws_region}.amazonaws.com/${aws_cognito_user_pool.main[0].id}/.well-known/jwks.json" : null
    issuer                = var.create_cognito_user_pool ? "https://cognito-idp.${var.aws_region}.amazonaws.com/${aws_cognito_user_pool.main[0].id}" : null
    logout_endpoint       = var.create_cognito_user_pool && var.cognito_create_domain ? "https://${aws_cognito_user_pool_domain.main[0].domain}.auth.${var.aws_region}.amazoncognito.com/logout" : null
  }
}

output "cognito_iam_roles" {
  description = "IAM roles for Cognito authentication"
  value = {
    authenticated_role_arn   = var.create_cognito_identity_pool ? aws_iam_role.cognito_authenticated[0].arn : null
    unauthenticated_role_arn = var.create_cognito_identity_pool && var.cognito_allow_unauthenticated_identities ? aws_iam_role.cognito_unauthenticated[0].arn : null
  }
}

output "cognito_security_configuration" {
  description = "Cognito security and configuration details"
  value = {
    user_pool = {
      name                 = var.create_cognito_user_pool ? aws_cognito_user_pool.main[0].name : null
      mfa_enabled         = var.create_cognito_user_pool ? aws_cognito_user_pool.main[0].mfa_configuration != "OFF" : null
      advanced_security   = var.create_cognito_user_pool && var.enable_cognito_advanced_security
      device_tracking     = var.create_cognito_user_pool && var.cognito_enable_device_tracking
      password_policy     = var.create_cognito_user_pool ? {
        minimum_length = aws_cognito_user_pool.main[0].password_policy[0].minimum_length
        require_uppercase = aws_cognito_user_pool.main[0].password_policy[0].require_uppercase
        require_lowercase = aws_cognito_user_pool.main[0].password_policy[0].require_lowercase
        require_numbers   = aws_cognito_user_pool.main[0].password_policy[0].require_numbers
        require_symbols   = aws_cognito_user_pool.main[0].password_policy[0].require_symbols
      } : null
      custom_attributes   = var.create_cognito_user_pool ? aws_cognito_user_pool.main[0].schema : null
    }
    client = {
      name                    = var.create_cognito_user_pool ? aws_cognito_user_pool_client.main[0].name : null
      explicit_auth_flows    = var.create_cognito_user_pool ? aws_cognito_user_pool_client.main[0].explicit_auth_flows : null
      access_token_validity  = var.create_cognito_user_pool ? aws_cognito_user_pool_client.main[0].access_token_validity : null
      id_token_validity      = var.create_cognito_user_pool ? aws_cognito_user_pool_client.main[0].id_token_validity : null
      refresh_token_validity = var.create_cognito_user_pool ? aws_cognito_user_pool_client.main[0].refresh_token_validity : null
    }
    identity_pool = {
      name                        = var.create_cognito_identity_pool ? aws_cognito_identity_pool.main[0].identity_pool_name : null
      allow_unauthenticated       = var.create_cognito_identity_pool ? aws_cognito_identity_pool.main[0].allow_unauthenticated_identities : null
      supported_providers         = var.create_cognito_identity_pool ? aws_cognito_identity_pool.main[0].supported_login_providers : null
    }
  }
}

# Cognito CloudWatch Alarms Outputs
output "cognito_sign_in_failures_alarm_arn" {
  description = "ARN of the Cognito sign-in failures alarm"
  value       = var.enable_detailed_monitoring && var.create_cognito_user_pool ? aws_cloudwatch_metric_alarm.cognito_sign_in_failures[0].arn : null
}

output "cognito_sign_ups_alarm_arn" {
  description = "ARN of the Cognito sign-ups alarm"
  value       = var.enable_detailed_monitoring && var.create_cognito_user_pool ? aws_cloudwatch_metric_alarm.cognito_sign_ups[0].arn : null
}

output "cognito_compromised_credentials_alarm_arn" {
  description = "ARN of the Cognito compromised credentials alarm"
  value       = var.enable_detailed_monitoring && var.create_cognito_user_pool && var.enable_cognito_advanced_security ? aws_cloudwatch_metric_alarm.cognito_compromised_credentials[0].arn : null
}

output "cognito_alerts_sns_topic_arn" {
  description = "ARN of the Cognito alerts SNS topic"
  value       = var.enable_detailed_monitoring && var.create_cognito_user_pool ? aws_sns_topic.cognito_alerts[0].arn : null
}

# Cognito Administration Commands
output "cognito_admin_commands" {
  description = "Useful Cognito administration commands"
  value = [
    "# Get Cognito User Pool details",
    var.create_cognito_user_pool ? "aws cognito-idp describe-user-pool --user-pool-id ${aws_cognito_user_pool.main[0].id}" : "echo 'Cognito User Pool not created'",
    "",
    "# List Cognito User Pool Clients",
    var.create_cognito_user_pool ? "aws cognito-idp list-user-pool-clients --user-pool-id ${aws_cognito_user_pool.main[0].id}" : "echo 'Cognito User Pool not created'",
    "",
    "# List users in Cognito User Pool",
    var.create_cognito_user_pool ? "aws cognito-idp list-users --user-pool-id ${aws_cognito_user_pool.main[0].id}" : "echo 'Cognito User Pool not created'",
    "",
    "# Create a new user in Cognito User Pool",
    var.create_cognito_user_pool ? "aws cognito-idp admin-create-user --user-pool-id ${aws_cognito_user_pool.main[0].id} --username test@example.com --temporary-password TempPass123!" : "echo 'Cognito User Pool not created'",
    "",
    "# Get Cognito Identity Pool details",
    var.create_cognito_identity_pool ? "aws cognito-identity describe-identity-pool --identity-pool-id ${aws_cognito_identity_pool.main[0].id}" : "echo 'Cognito Identity Pool not created'",
    "",
    "# Get JWT tokens for testing",
    var.create_cognito_user_pool ? "aws cognito-idp initiate-auth --client-id ${aws_cognito_user_pool_client.main[0].id} --auth-flow USER_PASSWORD_AUTH --auth-parameters USERNAME=test@example.com,PASSWORD=password" : "echo 'Cognito User Pool not created'",
    "",
    "# Update user attributes",
    var.create_cognito_user_pool ? "aws cognito-idp admin-update-user-attributes --user-pool-id ${aws_cognito_user_pool.main[0].id} --username test@example.com --user-attributes Name=custom:preferred_stores,Value='store1,store2'" : "echo 'Cognito User Pool not created'",
    "",
    "# Enable MFA for user",
    var.create_cognito_user_pool ? "aws cognito-idp admin-set-user-mfa-preference --user-pool-id ${aws_cognito_user_pool.main[0].id} --username test@example.com --software-token-mfa-settings Enabled=true,PreferredMfa=true" : "echo 'Cognito User Pool not created'",
    "",
    "# Get user pool metrics",
    "aws cloudwatch get-metric-data --metric-name SignInSuccesses --namespace AWS/Cognito --dimensions Name=UserPool,Value=${var.cognito_user_pool_name}",
    "",
    "# Delete a user from Cognito User Pool",
    var.create_cognito_user_pool ? "aws cognito-idp admin-delete-user --user-pool-id ${aws_cognito_user_pool.main[0].id} --username test@example.com" : "echo 'Cognito User Pool not created'"
  ]
}

# Cognito Integration Guide
output "cognito_integration_guide" {
  description = "Guide for integrating Cognito with GroceryOptima application"
  value = {
    frontend_integration = {
      javascript_sdk = "amazon-cognito-identity-js"
      react_sdk      = "@aws-amplify/ui-react"
      nextjs_sdk     = "next-auth"
      configuration = {
        region          = var.aws_region
        user_pool_id    = var.create_cognito_user_pool ? aws_cognito_user_pool.main[0].id : null
        client_id       = var.create_cognito_user_pool ? aws_cognito_user_pool_client.main[0].id : null
        identity_pool_id = var.create_cognito_identity_pool ? aws_cognito_identity_pool.main[0].id : null
        domain          = var.create_cognito_user_pool && var.cognito_create_domain ? aws_cognito_user_pool_domain.main[0].domain : null
      }
    },
    backend_integration = {
      python_sdk      = "boto3"
      nodejs_sdk      = "aws-sdk"
      java_sdk        = "aws-java-sdk-cognitoidp"
      authentication = {
        verify_tokens   = "Use JWT verification with public keys from /.well-known/jwks.json"
        user_lookup     = "Use AdminGetUser API for user details"
        custom_scopes   = "Validate resource server scopes in access tokens"
        refresh_tokens  = "Handle token refresh with RefreshToken flow"
      }
    },
    api_gateway_integration = {
      authorizer_type = "COGNITO_USER_POOLS"
      identity_source = "$request.header.Authorization"
      provider_arns   = var.create_cognito_user_pool ? [aws_cognito_user_pool.main[0].arn] : null
      scopes          = var.create_cognito_resource_server ? aws_cognito_resource_server.main[0].scope_identifiers : null
    },
    mobile_app_integration = {
      ios_sdk         = "AWSMobileClient"
      android_sdk     = "AWSMobileClient"
      react_native_sdk = "aws-amplify"
      configuration = {
        identity_pool_id = var.create_cognito_identity_pool ? aws_cognito_identity_pool.main[0].id : null
        region          = var.aws_region
        user_pool_id    = var.create_cognito_user_pool ? aws_cognito_user_pool.main[0].id : null
        client_id       = var.create_cognito_user_pool ? aws_cognito_user_pool_client.main[0].id : null
      }
    },
    security_best_practices = [
      "Use HTTPS for all authentication flows",
      "Implement proper token storage (HttpOnly cookies for web, Keychain for mobile)",
      "Enable MFA for sensitive operations",
      "Use resource server scopes for fine-grained access control",
      "Implement proper logout handling (revoke tokens)",
      "Regularly rotate client secrets if used",
      "Monitor authentication metrics and set up alerts",
      "Use advanced security features for threat detection"
    ],
    custom_attributes_usage = [
      "preferred_stores: JSON array of user's preferred store IDs",
      "shopping_preferences: JSON object with user shopping preferences",
      "Use AdminUpdateUserAttributes API to update custom attributes",
      "Custom attributes are included in ID tokens by default"
    ],
    testing_commands = [
      "# Test user registration",
      var.create_cognito_user_pool ? "aws cognito-idp sign-up --client-id ${aws_cognito_user_pool_client.main[0].id} --username test@example.com --password TestPass123! --user-attributes Name=email,Value=test@example.com" : "echo 'Cognito User Pool not created'",
      "",
      "# Test user confirmation",
      var.create_cognito_user_pool ? "aws cognito-idp confirm-sign-up --client-id ${aws_cognito_user_pool_client.main[0].id} --username test@example.com --confirmation-code 123456" : "echo 'Cognito User Pool not created'",
      "",
      "# Test authentication",
      var.create_cognito_user_pool ? "aws cognito-idp initiate-auth --client-id ${aws_cognito_user_pool_client.main[0].id} --auth-flow USER_PASSWORD_AUTH --auth-parameters USERNAME=test@example.com,PASSWORD=TestPass123!" : "echo 'Cognito User Pool not created'"
    ]
  }
}

# Secrets Manager Outputs
output "secrets_api_keys_arn" {
  description = "ARN of the API keys secret"
  value       = var.create_secrets_manager ? aws_secretsmanager_secret.api_keys[0].arn : null
}

output "secrets_database_credentials_arn" {
  description = "ARN of the database credentials secret"
  value       = var.create_secrets_manager ? aws_secretsmanager_secret.database_credentials[0].arn : null
}

output "secrets_agent_configurations_arn" {
  description = "ARN of the agent configurations secret"
  value       = var.create_secrets_manager ? aws_secretsmanager_secret.agent_configurations[0].arn : null
}

output "secrets_third_party_integrations_arn" {
  description = "ARN of the third-party integrations secret"
  value       = var.create_secrets_manager ? aws_secretsmanager_secret.third_party_integrations[0].arn : null
}

output "secrets_kms_key_arn" {
  description = "ARN of the KMS key for secrets encryption"
  value       = var.create_secrets_manager && var.enable_encryption ? aws_kms_key.secrets[0].arn : null
}

output "secrets_configuration" {
  description = "Secrets Manager configuration details"
  value = {
    secrets_enabled      = var.create_secrets_manager
    encryption_enabled   = var.create_secrets_manager && var.enable_encryption
    rotation_enabled     = var.create_secrets_manager && var.enable_secrets_rotation
    replica_regions      = var.secrets_replica_regions
    rotation_interval    = var.secrets_rotation_interval_days
    secrets = {
      api_keys = {
        name = var.create_secrets_manager ? aws_secretsmanager_secret.api_keys[0].name : null
        arn  = var.create_secrets_manager ? aws_secretsmanager_secret.api_keys[0].arn : null
      }
      database_credentials = {
        name = var.create_secrets_manager ? aws_secretsmanager_secret.database_credentials[0].name : null
        arn  = var.create_secrets_manager ? aws_secretsmanager_secret.database_credentials[0].arn : null
      }
      agent_configurations = {
        name = var.create_secrets_manager ? aws_secretsmanager_secret.agent_configurations[0].name : null
        arn  = var.create_secrets_manager ? aws_secretsmanager_secret.agent_configurations[0].arn : null
      }
      third_party_integrations = {
        name = var.create_secrets_manager ? aws_secretsmanager_secret.third_party_integrations[0].name : null
        arn  = var.create_secrets_manager ? aws_secretsmanager_secret.third_party_integrations[0].arn : null
      }
    }
  }
}

# Secrets Manager IAM Policies
output "secrets_read_policy_arn" {
  description = "ARN of the IAM policy for reading secrets"
  value       = var.create_secrets_manager ? aws_iam_policy.secrets_read_policy[0].arn : null
}

output "secrets_write_policy_arn" {
  description = "ARN of the IAM policy for writing secrets"
  value       = var.create_secrets_manager ? aws_iam_policy.secrets_write_policy[0].arn : null
}

# Secrets Manager CloudWatch Alarms Outputs
output "secrets_rotation_failure_alarm_arn" {
  description = "ARN of the secrets rotation failure alarm"
  value       = var.enable_detailed_monitoring && var.create_secrets_manager && var.enable_secrets_rotation ? aws_cloudwatch_metric_alarm.secrets_rotation_failure[0].arn : null
}

output "secrets_access_denied_alarm_arn" {
  description = "ARN of the secrets access denied alarm"
  value       = var.enable_detailed_monitoring && var.create_secrets_manager ? aws_cloudwatch_metric_alarm.secrets_access_denied[0].arn : null
}

output "secrets_alerts_sns_topic_arn" {
  description = "ARN of the secrets alerts SNS topic"
  value       = var.enable_detailed_monitoring && var.create_secrets_manager ? aws_sns_topic.secrets_alerts[0].arn : null
}

# Secrets Manager Administration Commands
output "secrets_admin_commands" {
  description = "Useful Secrets Manager administration commands"
  value = [
    "# Get all secrets",
    var.create_secrets_manager ? "aws secretsmanager list-secrets --region ${var.aws_region}" : "echo 'Secrets Manager not created'",
    "",
    "# Get secret value",
    var.create_secrets_manager ? "aws secretsmanager get-secret-value --secret-id ${aws_secretsmanager_secret.api_keys[0].name}" : "echo 'Secrets Manager not created'",
    "",
    "# Update secret value",
    var.create_secrets_manager ? "aws secretsmanager update-secret --secret-id ${aws_secretsmanager_secret.api_keys[0].name} --secret-string '{\"new_key\":\"new_value\"}'" : "echo 'Secrets Manager not created'",
    "",
    "# Get secret metadata",
    var.create_secrets_manager ? "aws secretsmanager describe-secret --secret-id ${aws_secretsmanager_secret.database_credentials[0].name}" : "echo 'Secrets Manager not created'",
    "",
    "# List secret versions",
    var.create_secrets_manager ? "aws secretsmanager list-secret-version-ids --secret-id ${aws_secretsmanager_secret.agent_configurations[0].name}" : "echo 'Secrets Manager not created'",
    "",
    "# Force rotate secret",
    var.create_secrets_manager && var.enable_secrets_rotation ? "aws secretsmanager rotate-secret --secret-id ${aws_secretsmanager_secret.database_credentials[0].name} --rotation-lambda-arn ${aws_lambda_function.secrets_rotation[0].arn}" : "echo 'Secrets rotation not enabled'",
    "",
    "# Get rotation status",
    var.create_secrets_manager && var.enable_secrets_rotation ? "aws secretsmanager describe-secret --secret-id ${aws_secretsmanager_secret.database_credentials[0].name} --query RotationEnabled" : "echo 'Secrets rotation not enabled'",
    "",
    "# Replicate secret to another region",
    var.create_secrets_manager && length(var.secrets_replica_regions) > 0 ? "aws secretsmanager replicate-secret-to-regions --secret-id ${aws_secretsmanager_secret.api_keys[0].name} --add-replica-regions Region=${var.secrets_replica_regions[0]}" : "echo 'No replica regions configured'",
    "",
    "# Delete secret (with recovery window)",
    var.create_secrets_manager ? "aws secretsmanager delete-secret --secret-id ${aws_secretsmanager_secret.third_party_integrations[0].name} --recovery-window-in-days 7" : "echo 'Secrets Manager not created'"
  ]
}

# Secrets Manager Integration Guide
output "secrets_integration_guide" {
  description = "Guide for integrating Secrets Manager with GroceryOptima application"
  value = {
    application_integration = {
      aws_sdk = "boto3 (Python), aws-sdk (Node.js), AWS SDK (Java)"
      authentication = "Use IAM roles or temporary credentials for access"
      caching = "Implement local caching with TTL to reduce API calls"
      error_handling = "Handle AccessDenied, ResourceNotFound, and throttling errors"
    },
    agent_configuration = {
      environment_variables = "Load secrets as environment variables at startup"
      configuration_files = "Generate configuration files from secrets at runtime"
      hot_reloading = "Implement mechanism to reload secrets without restart"
      validation = "Validate secret structure and required fields"
    },
    security_best_practices = [
      "Use IAM roles instead of access keys for EC2/ECS/EKS",
      "Implement least privilege access with specific secret ARNs",
      "Enable encryption at rest with KMS customer managed keys",
      "Set up automatic rotation for database credentials",
      "Monitor access patterns and set up alerts for anomalies",
      "Use secret versioning for rollback capabilities",
      "Implement proper error handling for secret access failures",
      "Regular audit of secret access and usage patterns"
    ],
    secrets_structure = {
      api_keys = {
        google_maps_api_key = "Google Maps API key for routing",
        openai_api_key = "OpenAI API key for AI item parsing",
        bedrock_agent_api_key = "AWS Bedrock API key for orchestration",
        jwt_secret = "JWT signing secret for authentication",
        encryption_key = "Application-level data encryption key",
        webhook_secret = "Secret for webhook signature validation",
        slack_webhook_url = "Slack webhook for notifications",
        datadog_api_key = "Datadog API key for monitoring"
      },
      database_credentials = {
        username = "Database master username",
        password = "Database master password",
        host = "Database endpoint address",
        port = "Database port number",
        database_name = "Database name",
        connection_string = "Complete connection string",
        ssl_mode = "SSL connection mode",
        ssl_cert_path = "Path to SSL certificate"
      },
      agent_configurations = {
        item_parser_agent = {
          model_endpoint = "AI model endpoint URL",
          api_key = "API key for model service",
          confidence_threshold = "Minimum confidence for parsing"
        },
        catalog_matching_agent = {
          opensearch_endpoint = "OpenSearch cluster endpoint",
          similarity_threshold = "Similarity threshold for matching",
          cache_ttl = "Cache time-to-live in seconds"
        },
        price_availability_agent = {
          store_apis = "Map of store APIs for price availability checking",
          cache_ttl = "Cache TTL for price data",
          rate_limits = "Rate limits per store API"
        },
        routing_cost_agent = {
          maps_api_key = "Google Maps API key",
          fuel_cost_per_gallon = "Average fuel cost",
          vehicle_efficiency = "Miles per gallon"
        },
        multi_store_optimization_agent = {
          max_stores = "Maximum stores to consider",
          optimization_timeout = "Timeout in seconds",
          parallel_processing = "Enable parallel processing"
        },
        store_integration_agent = {
          supported_stores = "List of supported store identifiers",
          api_timeouts = "API timeouts per store",
          retry_attempts = "Maximum retry attempts"
        },
        orchestration_agent = {
          max_concurrent_agents = "Max concurrent agents",
          timeout_seconds = "Orchestration timeout",
          retry_policy = "Retry policy configuration"
        }
      },
      third_party_integrations = {
        stripe = {
          publishable_key = "Stripe publishable key",
          secret_key = "Stripe secret key",
          webhook_secret = "Stripe webhook secret"
        },
        sendgrid = {
          api_key = "SendGrid API key",
          from_email = "From email address",
          from_name = "From display name"
        },
        twilio = {
          account_sid = "Twilio account SID",
          auth_token = "Twilio auth token",
          phone_number = "Twilio phone number"
        },
        redis = {
          host = "Redis cluster endpoint",
          port = "Redis port",
          password = "Redis password",
          tls_enabled = "TLS encryption enabled"
        },
        opensearch = {
          endpoint = "OpenSearch endpoint",
          username = "Master username",
          password = "Master password",
          region = "AWS region"
        }
      }
    },
    deployment_considerations = [
      "Use Terraform or CloudFormation for secret creation",
      "Implement proper backup and recovery procedures",
      "Set up cross-region replication for disaster recovery",
      "Configure appropriate KMS key policies for access control",
      "Implement secret rotation in non-production environments first",
      "Document secret naming conventions and structure",
      "Set up monitoring and alerting for secret access patterns",
      "Plan for secret updates and application restart procedures"
    ],
    testing_commands = [
      "# Test secret retrieval",
      var.create_secrets_manager ? "aws secretsmanager get-secret-value --secret-id ${aws_secretsmanager_secret.api_keys[0].name} --query SecretString --output text | jq ." : "echo 'Secrets Manager not created'",
      "",
      "# Test secret update",
      var.create_secrets_manager ? "aws secretsmanager update-secret --secret-id ${aws_secretsmanager_secret.api_keys[0].name} --secret-string '{\"test_key\":\"test_value\"}'" : "echo 'Secrets Manager not created'",
      "",
      "# Test secret rotation",
      var.create_secrets_manager && var.enable_secrets_rotation ? "aws secretsmanager rotate-secret --secret-id ${aws_secretsmanager_secret.database_credentials[0].name}" : "echo 'Secrets rotation not enabled'",
      "",
      "# Validate secret structure",
      var.create_secrets_manager ? "aws secretsmanager get-secret-value --secret-id ${aws_secretsmanager_secret.agent_configurations[0].name} --query SecretString --output text | jq '.item_parser_agent.confidence_threshold'" : "echo 'Secrets Manager not created'"
    ]
  }
}

# CloudWatch Monitoring Outputs
output "cloudwatch_log_groups" {
  description = "CloudWatch log groups for monitoring and logging"
  value = {
    rds_logs = var.create_cloudwatch_monitoring && var.create_rds ? aws_cloudwatch_log_group.rds_logs[0].name : null
    redis_logs = var.create_cloudwatch_monitoring && var.create_redis ? aws_cloudwatch_log_group.redis_logs[0].name : null
    opensearch_logs = var.create_cloudwatch_monitoring && var.create_opensearch ? aws_cloudwatch_log_group.opensearch_logs[0].name : null
    eks_logs = var.create_cloudwatch_monitoring && var.create_eks_cluster ? aws_cloudwatch_log_group.eks_logs[0].name : null
    api_gateway_logs = var.create_cloudwatch_monitoring && var.create_api_gateway ? aws_cloudwatch_log_group.api_gateway_logs[0].name : null
    cognito_logs = var.create_cloudwatch_monitoring && var.create_cognito_user_pool ? aws_cloudwatch_log_group.cognito_logs[0].name : null
    secrets_manager_logs = var.create_cloudwatch_monitoring && var.create_secrets_manager ? aws_cloudwatch_log_group.secrets_manager_logs[0].name : null
    vpc_flow_logs = var.create_cloudwatch_monitoring && var.enable_vpc_flow_logs ? aws_cloudwatch_log_group.vpc_flow_logs[0].name : null
    application_logs = var.create_cloudwatch_monitoring ? aws_cloudwatch_log_group.application_logs[0].name : null
  }
}

output "cloudwatch_kms_key_arn" {
  description = "KMS key ARN for CloudWatch Logs encryption"
  value       = var.create_cloudwatch_monitoring && var.enable_encryption ? aws_kms_key.cloudwatch[0].arn : null
}

output "cloudwatch_dashboard_url" {
  description = "URL for CloudWatch dashboard"
  value       = var.create_cloudwatch_monitoring && var.create_cloudwatch_dashboard ? "https://${var.aws_region}.console.aws.amazon.com/cloudwatch/home?region=${var.aws_region}#dashboards:name=${aws_cloudwatch_dashboard.main[0].dashboard_name}" : null
}

output "cloudwatch_alarms" {
  description = "CloudWatch alarms for monitoring"
  value = {
    # RDS Alarms
    rds_cpu = var.enable_detailed_monitoring && var.create_rds ? aws_cloudwatch_metric_alarm.rds_cpu_utilization[0].arn : null
    rds_storage = var.enable_detailed_monitoring && var.create_rds ? aws_cloudwatch_metric_alarm.rds_free_storage_space[0].arn : null
    rds_connections = var.enable_detailed_monitoring && var.create_rds ? aws_cloudwatch_metric_alarm.rds_database_connections[0].arn : null

    # Redis Alarms
    redis_cpu = var.enable_detailed_monitoring && var.create_redis ? aws_cloudwatch_metric_alarm.redis_cpu_utilization[0].arn : null
    redis_memory = var.enable_detailed_monitoring && var.create_redis ? aws_cloudwatch_metric_alarm.redis_memory_utilization[0].arn : null
    redis_connections = var.enable_detailed_monitoring && var.create_redis ? aws_cloudwatch_metric_alarm.redis_curr_connections[0].arn : null

    # OpenSearch Alarms
    opensearch_cpu = var.enable_detailed_monitoring && var.create_opensearch ? aws_cloudwatch_metric_alarm.opensearch_cpu_utilization[0].arn : null
    opensearch_storage = var.enable_detailed_monitoring && var.create_opensearch ? aws_cloudwatch_metric_alarm.opensearch_free_storage_space[0].arn : null
    opensearch_status = var.enable_detailed_monitoring && var.create_opensearch ? aws_cloudwatch_metric_alarm.opensearch_cluster_status_red[0].arn : null

    # API Gateway Alarms
    api_5xx_errors = var.enable_detailed_monitoring && var.create_api_gateway ? aws_cloudwatch_metric_alarm.api_gateway_5xx_error[0].arn : null
    api_latency = var.enable_detailed_monitoring && var.create_api_gateway ? aws_cloudwatch_metric_alarm.api_gateway_latency[0].arn : null

    # Composite Alarm
    overall_health = var.create_cloudwatch_monitoring && var.create_composite_alarm ? aws_cloudwatch_composite_alarm.overall_health[0].arn : null
  }
}

output "monitoring_sns_topic_arn" {
  description = "ARN of the SNS topic for monitoring alerts"
  value       = var.create_cloudwatch_monitoring ? aws_sns_topic.monitoring_alerts[0].arn : null
}

output "monitoring_event_rules" {
  description = "CloudWatch event rules for automated monitoring"
  value = {
    rds_maintenance = var.create_cloudwatch_monitoring && var.create_rds ? aws_cloudwatch_event_rule.rds_maintenance[0].arn : null
    security_events = var.create_cloudwatch_monitoring ? aws_cloudwatch_event_rule.security_events[0].arn : null
  }
}

output "xray_sampling_rule_arn" {
  description = "ARN of X-Ray sampling rule"
  value       = var.create_cloudwatch_monitoring && var.enable_xray ? aws_xray_sampling_rule.main[0].arn : null
}

output "monitoring_configuration" {
  description = "CloudWatch monitoring configuration details"
  value = {
    monitoring_enabled = var.create_cloudwatch_monitoring
    dashboard_enabled = var.create_cloudwatch_monitoring && var.create_cloudwatch_dashboard
    encryption_enabled = var.create_cloudwatch_monitoring && var.enable_encryption
    xray_enabled = var.create_cloudwatch_monitoring && var.enable_xray
    vpc_flow_logs_enabled = var.create_cloudwatch_monitoring && var.enable_vpc_flow_logs
    composite_alarm_enabled = var.create_cloudwatch_monitoring && var.create_composite_alarm
    event_rules_enabled = var.create_cloudwatch_monitoring && var.enable_event_rules

    log_retention_days = var.cloudwatch_log_retention_days
    alarm_evaluation_periods = var.alarm_evaluation_periods
    alarm_period = var.alarm_period

    thresholds = {
      rds_cpu = var.rds_cpu_threshold
      rds_storage = var.rds_free_storage_threshold
      redis_cpu = var.redis_cpu_threshold
      redis_memory = var.redis_memory_threshold
      opensearch_cpu = var.opensearch_cpu_threshold
      opensearch_storage = var.opensearch_free_storage_threshold
      api_5xx_errors = var.api_5xx_threshold
      api_latency = var.api_latency_threshold
    }

    notifications = {
      email_enabled = var.alarm_email != ""
      email_address = var.alarm_email
      sns_topic_arn = var.create_cloudwatch_monitoring ? aws_sns_topic.monitoring_alerts[0].arn : null
    }

    xray_configuration = var.create_cloudwatch_monitoring && var.enable_xray ? {
      sampling_rate = aws_xray_sampling_rule.main[0].fixed_rate
      reservoir_size = aws_xray_sampling_rule.main[0].reservoir_size
      service_name = "groceryoptima"
      environment = var.environment
    } : null

    cost_optimization = {
      enabled = var.enable_monitoring_cost_optimization
      detailed_monitoring_interval = var.detailed_monitoring_interval
      log_retention_optimization = var.cloudwatch_log_retention_days <= 30
    }
  }
}

# CloudWatch Monitoring Administration Commands
output "monitoring_admin_commands" {
  description = "Useful CloudWatch monitoring administration commands"
  value = [
    "# View CloudWatch dashboard",
    var.create_cloudwatch_monitoring && var.create_cloudwatch_dashboard ? "open https://${var.aws_region}.console.aws.amazon.com/cloudwatch/home?region=${var.aws_region}#dashboards:name=${aws_cloudwatch_dashboard.main[0].dashboard_name}" : "echo 'CloudWatch dashboard not created'",
    "",
    "# List all CloudWatch alarms",
    "aws cloudwatch describe-alarms --region ${var.aws_region}",
    "",
    "# Get alarm history",
    var.create_cloudwatch_monitoring ? "aws cloudwatch describe-alarm-history --alarm-name ${aws_cloudwatch_metric_alarm.rds_cpu_utilization[0].alarm_name} --region ${var.aws_region}" : "echo 'RDS CPU alarm not created'",
    "",
    "# View log groups",
    "aws logs describe-log-groups --region ${var.aws_region}",
    "",
    "# Query logs with Insights",
    var.create_cloudwatch_monitoring ? "aws logs start-query --log-group-name ${aws_cloudwatch_log_group.application_logs[0].name} --start-time $(date -d '1 hour ago' +%s) --end-time $(date +%s) --query-string 'fields @timestamp, @message | sort @timestamp desc | limit 20' --region ${var.aws_region}" : "echo 'Application logs not created'",
    "",
    "# Set up metric filter for log monitoring",
    var.create_cloudwatch_monitoring ? "aws logs put-metric-filter --log-group-name ${aws_cloudwatch_log_group.application_logs[0].name} --filter-name ErrorFilter --filter-pattern '[timestamp, request_id, level=ERROR, message]' --metric-transformations metricName=ErrorCount,metricNamespace=GroceryOptima/Logs,metricValue=1 --region ${var.aws_region}" : "echo 'Application logs not created'",
    "",
    "# Get X-Ray service graph",
    var.create_cloudwatch_monitoring && var.enable_xray ? "aws xray get-service-graph --start-time $(date -d '1 hour ago' +%s) --end-time $(date +%s) --region ${var.aws_region}" : "echo 'X-Ray not enabled'",
    "",
    "# Enable detailed monitoring for EC2 instances",
    "aws ec2 monitor-instances --instance-ids YOUR_INSTANCE_ID --region ${var.aws_region}",
    "",
    "# Get metric statistics",
    "aws cloudwatch get-metric-statistics --namespace AWS/RDS --metric-name CPUUtilization --dimensions Name=DBInstanceIdentifier,Value=${var.rds_identifier} --start-time $(date -d '1 day ago' +%s) --end-time $(date +%s) --period 300 --statistics Average --region ${var.aws_region}",
    "",
    "# Create custom metric",
    "aws cloudwatch put-metric-data --namespace GroceryOptima/Custom --metric-name ShoppingRequests --value 1 --timestamp $(date +%s) --region ${var.aws_region}",
    "",
    "# Get billing metrics",
    "aws cloudwatch get-metric-statistics --namespace AWS/Billing --metric-name EstimatedCharges --dimensions Name=Currency,Value=USD --start-time $(date -d '30 days ago' +%s) --end-time $(date +%s) --period 86400 --statistics Maximum --region ${var.aws_region}"
  ]
}

# CloudWatch Monitoring Best Practices Guide
output "monitoring_best_practices_guide" {
  description = "Guide for CloudWatch monitoring best practices and implementation"
  value = {
    log_management = {
      retention_strategy = "Configure appropriate retention periods based on compliance and debugging needs"
      log_levels = "Use structured logging with consistent log levels (ERROR, WARN, INFO, DEBUG)"
      filtering = "Implement metric filters for common patterns (errors, warnings, performance)"
      aggregation = "Use CloudWatch Logs Insights for log analysis and troubleshooting"
    },
    alarm_configuration = {
      thresholds = "Set alarm thresholds based on historical data and business requirements"
      evaluation_periods = "Use multiple evaluation periods to reduce false positives"
      actions = "Configure appropriate actions (SNS notifications, Auto Scaling, Lambda functions)"
      composite_alarms = "Use composite alarms for complex conditions and overall health monitoring"
    },
    dashboard_design = {
      widgets = "Choose appropriate widget types (line, stacked, number, table) for different metrics"
      time_ranges = "Set appropriate time ranges for different monitoring needs"
      refresh_rates = "Configure dashboard refresh rates based on operational requirements"
      sharing = "Share dashboards with team members and stakeholders"
    },
    performance_monitoring = {
      custom_metrics = "Implement custom metrics for business-specific KPIs"
      anomaly_detection = "Use CloudWatch anomaly detection for dynamic thresholds"
      correlation = "Correlate metrics across different services and components"
      alerting = "Set up alerts for performance degradation and resource constraints"
    },
    cost_optimization = {
      log_retention = "Configure appropriate log retention periods to control costs"
      metric_resolution = "Use standard resolution (60s) for most metrics, detailed (1s) only when needed"
      dashboard_usage = "Limit dashboard refresh rates to reduce API calls"
      data_archival = "Archive old logs to S3 for cost-effective long-term retention"
    },
    security_monitoring = {
      access_logging = "Enable CloudTrail integration for AWS API call monitoring"
      vpc_flow_logs = "Monitor network traffic patterns and security group changes"
      guardduty_integration = "Integrate with GuardDuty for threat detection"
      compliance_alerts = "Set up alerts for security configuration changes"
    },
    operational_excellence = {
      runbooks = "Create runbooks for common alert responses and troubleshooting"
      escalation = "Implement escalation procedures for critical alerts"
      automation = "Use CloudWatch Events and EventBridge for automated responses"
      reporting = "Generate regular reports on system performance and availability"
    },
    implementation_checklist = [
      "✅ Configure CloudWatch log groups for all services",
      "✅ Set up CloudWatch alarms with appropriate thresholds",
      "✅ Create CloudWatch dashboard for system overview",
      "✅ Enable SNS notifications for alerts",
      "✅ Configure X-Ray for distributed tracing (optional)",
      "✅ Set up CloudWatch Events for automated monitoring",
      "✅ Implement custom metrics for application-specific monitoring",
      "✅ Configure VPC flow logs for network monitoring",
      "✅ Set up CloudWatch Logs Insights for log analysis",
      "✅ Implement cost optimization measures",
      "✅ Create runbooks for alert response procedures",
      "✅ Set up regular monitoring reviews and optimizations"
    ],
    troubleshooting_guide = [
      "Check CloudWatch agent status on EC2 instances",
      "Verify IAM permissions for CloudWatch access",
      "Review log retention policies and storage costs",
      "Monitor CloudWatch API usage and throttling",
      "Validate alarm configurations and thresholds",
      "Review dashboard performance and refresh rates",
      "Check X-Ray daemon configuration for tracing",
      "Monitor SNS topic delivery and subscription status",
      "Review CloudWatch Events rules and targets",
      "Audit CloudWatch Logs encryption and KMS keys"
    ],
    integration_patterns = {
      application_logging = "Use structured JSON logging with consistent field names"
      metric_collection = "Implement custom metrics for business KPIs and performance indicators"
      alerting_workflows = "Create automated workflows using CloudWatch Events and Lambda"
      cross_account_monitoring = "Set up cross-account CloudWatch dashboards and alerts"
      third_party_tools = "Integrate with monitoring tools like Datadog, New Relic, or Splunk"
    }
  }
}
