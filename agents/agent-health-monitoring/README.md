# Agent Health Monitoring and Automatic Recovery System

The Agent Health Monitoring and Automatic Recovery System provides comprehensive health monitoring, intelligent recovery mechanisms, and alerting for the entire GroceryOptima agent ecosystem. It ensures high availability, fault tolerance, and proactive issue resolution across all agents.

## 🚀 Features

- **Real-Time Health Monitoring**: Continuous monitoring of all agent instances using multiple strategies
- **Multiple Health Check Types**: HTTP, TCP, Ping, Custom, and Agent-Specific health checks
- **Intelligent Recovery**: Automatic recovery with strategies like Restart, Failover, Scale-up, Load Shedding
- **Circuit Breaker Pattern**: Prevents cascade failures and enables graceful degradation
- **Comprehensive Alerting**: Multi-channel notifications (Email, Slack, SMS, Webhook)
- **Performance Metrics**: Detailed performance monitoring and trend analysis
- **Predictive Analytics**: Early warning system for potential failures
- **Web Dashboard**: Real-time monitoring dashboard with customizable widgets
- **API Integration**: RESTful API for integration with existing systems
- **MCP Protocol Support**: Full Model Context Protocol integration

## 📋 Table of Contents

- [Installation](#installation)
- [Quick Start](#quick-start)
- [Architecture](#architecture)
- [Health Monitoring](#health-monitoring)
- [Recovery Mechanisms](#recovery-mechanisms)
- [Alerting System](#alerting-system)
- [Performance Monitoring](#performance-monitoring)
- [Dashboard](#dashboard)
- [Configuration](#configuration)
- [Examples](#examples)
- [Best Practices](#best-practices)

## 🛠️ Installation

### Prerequisites

- Python 3.8+
- aiohttp (for HTTP health checks)
- psutil (for system resource monitoring)
- asyncpg (for PostgreSQL integration)
- Agent Registration System (already installed)

### Installation

```bash
# Navigate to the Agent Health Monitoring directory
cd agents/agent-health-monitoring

# Install dependencies
pip install aiohttp psutil asyncpg

# For production deployment
pip install gunicorn uvicorn fastapi uvicorn[standard]

# For email notifications
pip install aiosmtplib

# For Slack notifications
pip install slack-sdk

# For SMS notifications (Twilio)
pip install twilio
```

## 🚀 Quick Start

### Basic Health Monitoring

```python
from agents.agent_health_monitoring import HealthMonitor
from agents.agent_registration_system import AgentRegistry

# Create agent registry
registry = AgentRegistry()

# Create health monitor
health_monitor = HealthMonitor(registry, {
    'enable_monitoring': True,
    'monitoring_interval': 30
})

# Initialize and start monitoring
await health_monitor.initialize()

# Perform health check on specific instance
result = await health_monitor.force_health_check("item-parser-001")
print(f"Health Status: {result.status.value}")
print(f"Response Time: {result.response_time:.3f}s")

# Get health metrics
metrics = await health_monitor.get_health_metrics("item-parser-001")
print(f"Overall Health: {metrics.overall_health.value}")
print(f"Health Score: {metrics.health_score:.2f}")

# Clean up
await health_monitor.close()
```

### Automatic Recovery

```python
# Configure recovery for failed instances
recovery_config = {
    'strategy': 'restart',
    'max_retry_attempts': 3,
    'retry_delay_seconds': 30.0,
    'enable_circuit_breaker': True
}

# Execute recovery
success = await health_monitor.recovery_manager.execute_recovery(
    "item-parser-agent",
    "item-parser-001",
    "Health check failed",
    recovery_config
)

print(f"Recovery successful: {success}")
```

### Alert Management

```python
# Create alert
alert_id = await health_monitor.alert_manager.create_alert(
    rule=AlertRule(
        rule_id="high_error_rate",
        name="High Error Rate",
        description="Agent has high error rate",
        severity=AlertSeverity.HIGH,
        channels=["email", "slack"]
    ),
    agent_id="item-parser-agent",
    instance_id="item-parser-001",
    title="High Error Rate Detected",
    message="Error rate has exceeded 10% threshold"
)

# Acknowledge alert
await health_monitor.acknowledge_alert(alert_id, "admin_user")

# Get active alerts
alerts = await health_monitor.get_alerts()
for alert in alerts:
    print(f"[{alert.severity.value}] {alert.title}")
```

## 🏗️ Architecture

### Core Components

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Health        │ -> │   Recovery       │ -> │   Alert         │
│   Monitor       │    │   Manager        │    │   Manager       │
│                 │    │                  │    │                 │
│ • Health Checks │    │ • Circuit       │    │ • Notifications │
│ • Trend Analysis│    │   Breaker        │    │ • Escalation    │
│ • Metrics       │    │ • Auto Recovery  │    │ • History       │
└─────────────────┘    └──────────────────┘    └─────────────────┘
         │                       │                       │
         v                       v                       v
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Web           │    │   REST API       │    │   MCP           │
│   Dashboard     │    │   Endpoints      │    │   Integration   │
│                 │    │                  │    │                 │
│ • Real-time     │    │ • Health Status  │    │ • Health        │
│   Charts        │    │ • Metrics        │    │   Reporting     │
│ • Alert View    │    │ • Configuration  │    │ • Status        │
│ • Topology      │    │                  │    │   Updates       │
└─────────────────┘    └──────────────────┘    └─────────────────┘
```

### Health Monitoring Flow

```python
# Complete health monitoring workflow
async def health_monitoring_workflow():
    while monitoring_active:
        # 1. Get all active agent instances
        instances = await registry.get_agent_instances()

        # 2. Perform health checks
        for instance in instances:
            result = await health_check_executor.execute_health_check(
                instance, config
            )

            # 3. Store health result
            health_history[instance.instance_id].append(result)

            # 4. Calculate health status
            health_status = calculate_health_status(instance.instance_id, config)

            # 5. Update instance status
            await registry.update_instance_health(instance.instance_id, health_status)

            # 6. Check for alerts
            if health_status == HealthStatus.UNHEALTHY:
                await create_health_alert(instance, result)

            # 7. Trigger recovery if needed
            if health_status == HealthStatus.UNHEALTHY:
                await recovery_manager.execute_recovery(
                    instance.agent_id, instance.instance_id,
                    result.error_message, recovery_config
                )

        # 8. Collect performance metrics
        await collect_performance_metrics()

        # 9. Analyze trends and predict issues
        await analyze_health_trends()

        # 10. Update dashboard
        await update_dashboard()

        await asyncio.sleep(monitoring_interval)
```

## 💊 Health Monitoring

### Health Check Strategies

#### HTTP Health Checks

```python
# HTTP health check configuration
http_config = HealthCheckConfiguration(
    strategy=HealthCheckStrategy.HTTP,
    endpoint_path="/health",
    timeout_seconds=10.0,
    expected_status_codes=[200],
    expected_response_pattern="healthy"
)

# Execute HTTP health check
result = await health_check_executor._http_health_check(instance, http_config)
```

#### TCP Health Checks

```python
# TCP health check configuration
tcp_config = HealthCheckConfiguration(
    strategy=HealthCheckStrategy.TCP,
    timeout_seconds=5.0
)

# Execute TCP health check
result = await health_check_executor._tcp_health_check(instance, tcp_config)
```

#### Custom Health Checks

```python
# Custom health check function
async def custom_health_check(instance: AgentInstance) -> Dict[str, Any]:
    # Implement custom health logic
    response = await make_custom_api_call(instance)

    if response.get('status') == 'healthy':
        return {'healthy': True, 'details': response}
    else:
        return {'healthy': False, 'error': 'Custom check failed'}

# Configure custom health check
custom_config = HealthCheckConfiguration(
    strategy=HealthCheckStrategy.CUSTOM,
    custom_check_function=custom_health_check
)
```

#### Agent-Specific Health Checks

```python
# Orchestration agent specific checks
async def orchestration_health_check(instance: AgentInstance) -> HealthCheckResult:
    # Check workflow queue depth, active workflows, agent connectivity
    health_data = await check_orchestration_metrics(instance)

    if health_data['queue_depth'] > 100:
        return HealthCheckResult(
            instance.instance_id, instance.agent_id,
            HealthStatus.DEGRADED, 1.0,
            error_message="High queue depth"
        )

    return HealthCheckResult(
        instance.instance_id, instance.agent_id,
        HealthStatus.HEALTHY, 0.5
    )
```

### Health Status Calculation

```python
# Calculate overall health status
def calculate_health_status(instance_id: str, config: HealthCheckConfiguration) -> HealthStatus:
    history = health_history[instance_id]

    if len(history) < config.healthy_threshold:
        return HealthStatus.UNKNOWN

    # Check recent health results
    recent_results = history[-config.unhealthy_threshold:]

    unhealthy_count = sum(1 for r in recent_results if r.status == HealthStatus.UNHEALTHY)
    degraded_count = sum(1 for r in recent_results if r.status == HealthStatus.DEGRADED)
    healthy_count = sum(1 for r in recent_results if r.status == HealthStatus.HEALTHY)

    if unhealthy_count >= config.unhealthy_threshold:
        return HealthStatus.UNHEALTHY
    elif degraded_count > healthy_count:
        return HealthStatus.DEGRADED
    elif healthy_count >= config.healthy_threshold:
        return HealthStatus.HEALTHY
    else:
        return HealthStatus.UNKNOWN
```

### Health Metrics Collection

```python
# Comprehensive health metrics
metrics = HealthMetrics(
    agent_id="item-parser-agent",
    instance_id="item-parser-001",
    overall_health=HealthStatus.HEALTHY,
    health_score=0.95,
    response_time_seconds=0.245,
    response_time_avg=0.312,
    response_time_p95=0.456,
    response_time_p99=0.678,
    uptime_percentage=99.9,
    consecutive_failures=0,
    total_checks=1000,
    successful_checks=998,
    cpu_usage_percent=45.2,
    memory_usage_percent=68.7,
    active_connections=12,
    queue_depth=3,
    requests_per_second=25.5,
    error_rate_percent=0.2
)

# Store metrics
await registry.record_metric(
    metrics.agent_id,
    metrics.instance_id,
    "health_score",
    metrics.health_score,
    "ratio"
)
```

## 🔄 Recovery Mechanisms

### Recovery Strategies

#### Restart Recovery

```python
# Restart failed instance
async def restart_instance(agent_id: str, instance_id: str, config: RecoveryConfiguration) -> bool:
    try:
        # Send restart command via MCP or direct API
        restart_result = await send_restart_command(instance_id)

        if restart_result['success']:
            # Wait for instance to become healthy
            await wait_for_health_recovery(instance_id, config)

            # Reset recovery attempts
            recovery_manager.reset_recovery_attempts(instance_id)

            return True
        else:
            return False

    except Exception as e:
        logger.error(f"Restart failed for {instance_id}: {e}")
        return False
```

#### Failover Recovery

```python
# Failover to backup instance
async def failover_instance(agent_id: str, instance_id: str, config: RecoveryConfiguration) -> bool:
    try:
        # Find healthy backup instances
        instances = await registry.get_agent_instances(agent_id)
        backup_instances = [
            inst for inst in instances
            if inst.instance_id != instance_id and
            inst.health_status in [HealthStatus.HEALTHY, HealthStatus.DEGRADED]
        ]

        if not backup_instances:
            return False

        # Select best backup instance
        backup_instance = min(backup_instances, key=lambda x: x.load_score)

        # Promote backup instance
        await promote_backup_instance(backup_instance.instance_id)

        # Update routing
        await update_load_balancer(agent_id, backup_instance)

        # Suspend failed instance
        await suspend_instance(instance_id)

        return True

    except Exception as e:
        logger.error(f"Failover failed for {agent_id}: {e}")
        return False
```

#### Scale-Up Recovery

```python
# Scale up by starting additional instances
async def scale_up_instances(agent_id: str, config: RecoveryConfiguration) -> bool:
    try:
        # Check current instance count
        instances = await registry.get_agent_instances(agent_id)

        if len(instances) >= config.max_instances:
            return False

        # Start new instance
        new_instance = await start_new_instance(agent_id)

        if new_instance:
            # Wait for instance to register and become healthy
            await wait_for_instance_registration(new_instance.instance_id)
            await wait_for_health_recovery(new_instance.instance_id, config)

            # Update load balancer
            await update_load_balancer(agent_id, new_instance)

            return True

        return False

    except Exception as e:
        logger.error(f"Scale up failed for {agent_id}: {e}")
        return False
```

### Circuit Breaker Implementation

```python
# Circuit breaker for recovery mechanisms
class RecoveryCircuitBreaker:
    def __init__(self, failure_threshold=5, recovery_timeout=60):
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.failure_count = 0
        self.last_failure_time = None
        self.state = "closed"  # closed, open, half_open

    async def execute_with_circuit_breaker(self, recovery_func):
        if self.state == "open":
            if self._should_attempt_reset():
                self.state = "half_open"
            else:
                raise CircuitBreakerOpenException()

        try:
            result = await recovery_func()
            self._on_success()
            return result
        except Exception as e:
            self._on_failure()
            raise e

    def _on_success(self):
        self.failure_count = 0
        self.state = "closed"

    def _on_failure(self):
        self.failure_count += 1
        self.last_failure_time = datetime.utcnow()

        if self.failure_count >= self.failure_threshold:
            self.state = "open"

    def _should_attempt_reset(self) -> bool:
        if not self.last_failure_time:
            return True

        time_since_open = datetime.utcnow() - self.last_failure_time
        return time_since_open.total_seconds() >= self.recovery_timeout
```

## 🚨 Alerting System

### Alert Rules Configuration

```python
# Define alert rules
alert_rules = {
    "agent_unhealthy": AlertRule(
        rule_id="agent_unhealthy",
        name="Agent Unhealthy",
        description="Agent instance is unhealthy",
        severity=AlertSeverity.HIGH,
        condition={"health_status": "unhealthy"},
        channels=["email", "slack"],
        cooldown_seconds=300
    ),

    "high_error_rate": AlertRule(
        rule_id="high_error_rate",
        name="High Error Rate",
        description="Agent has high error rate",
        severity=AlertSeverity.HIGH,
        condition={"error_rate": {"gt": 0.1}},
        channels=["email", "slack"],
        cooldown_seconds=300,
        aggregation=AlertAggregation.AGENT_LEVEL
    ),

    "circuit_breaker_open": AlertRule(
        rule_id="circuit_breaker_open",
        name="Circuit Breaker Open",
        description="Circuit breaker opened for agent",
        severity=AlertSeverity.CRITICAL,
        condition={"circuit_breaker": "open"},
        channels=["email", "slack", "sms"],
        cooldown_seconds=60
    ),

    "response_time_spike": AlertRule(
        rule_id="response_time_spike",
        name="Response Time Spike",
        description="Agent response time increased significantly",
        severity=AlertSeverity.MEDIUM,
        condition={"response_time_trend": {"increase_factor": 2.0}},
        channels=["email"],
        cooldown_seconds=900
    )
}
```

### Multi-Channel Notifications

#### Email Notifications

```python
# Email notification configuration
email_config = {
    "enabled": True,
    "smtp_server": "smtp.gmail.com",
    "smtp_port": 587,
    "smtp_username": "alerts@groceryoptima.com",
    "smtp_password": "secure_password",
    "from_email": "alerts@groceryoptima.com",
    "recipients": ["admin@groceryoptima.com", "devops@groceryoptima.com"]
}

# Send email notification
async def send_email_notification(alert: Alert):
    msg = MIMEText(f"""
    Alert: {alert.title}

    {alert.message}

    Severity: {alert.severity.value}
    Agent: {alert.agent_id}
    Instance: {alert.instance_id}
    Time: {alert.created_at}

    Details: {alert.details}
    """)

    msg['Subject'] = f"GroceryOptima Alert: {alert.title}"
    msg['From'] = email_config['from_email']
    msg['To'] = ', '.join(email_config['recipients'])

    async with aiosmtplib.SMTP(
        hostname=email_config['smtp_server'],
        port=email_config['smtp_port'],
        username=email_config['smtp_username'],
        password=email_config['smtp_password']
    ) as smtp:
        await smtp.sendmail(email_config['from_email'], email_config['recipients'], msg.as_string())
```

#### Slack Notifications

```python
# Slack notification configuration
slack_config = {
    "enabled": True,
    "webhook_url": "https://hooks.slack.com/services/...",
    "channel": "#agent-alerts",
    "username": "GroceryOptima Monitor"
}

# Send Slack notification
async def send_slack_notification(alert: Alert):
    payload = {
        "channel": slack_config['channel'],
        "username": slack_config['username'],
        "text": f"🚨 *{alert.title}*\n{alert.message}",
        "attachments": [
            {
                "color": "danger" if alert.severity == AlertSeverity.CRITICAL else "warning",
                "fields": [
                    {"title": "Severity", "value": alert.severity.value, "short": True},
                    {"title": "Agent", "value": alert.agent_id, "short": True},
                    {"title": "Instance", "value": alert.instance_id, "short": True},
                    {"title": "Time", "value": alert.created_at.isoformat(), "short": True}
                ]
            }
        ]
    }

    async with aiohttp.ClientSession() as session:
        async with session.post(slack_config['webhook_url'], json=payload) as response:
            return response.status == 200
```

### Alert Aggregation and Correlation

```python
# Alert aggregation strategies
class AlertAggregator:
    def __init__(self, aggregation: AlertAggregation, window_seconds: int = 300):
        self.aggregation = aggregation
        self.window_seconds = window_seconds
        self.active_alerts = {}

    async def process_alert(self, alert: Alert) -> Optional[Alert]:
        if self.aggregation == AlertAggregation.INDIVIDUAL:
            return alert

        elif self.aggregation == AlertAggregation.AGENT_LEVEL:
            return await self._aggregate_by_agent(alert)

        elif self.aggregation == AlertAggregation.TIME_WINDOW:
            return await self._aggregate_by_time_window(alert)

        return alert

    async def _aggregate_by_agent(self, alert: Alert) -> Optional[Alert]:
        key = alert.agent_id

        if key in self.active_alerts:
            # Update existing alert
            existing = self.active_alerts[key]
            existing.message = f"Multiple alerts for {alert.agent_id}"
            existing.details['alert_count'] = existing.details.get('alert_count', 1) + 1
            existing.details['latest_alert'] = alert.message
            return None  # Don't create new alert

        else:
            # Create new aggregated alert
            alert.details['alert_count'] = 1
            self.active_alerts[key] = alert
            return alert

    async def _aggregate_by_time_window(self, alert: Alert) -> Optional[Alert]:
        current_time = datetime.utcnow()
        window_start = current_time - timedelta(seconds=self.window_seconds)

        # Count alerts in time window
        window_alerts = [
            a for a in self.active_alerts.values()
            if a.created_at >= window_start
        ]

        if len(window_alerts) >= 5:  # Threshold for aggregation
            # Create aggregated alert
            aggregated = Alert(
                alert_id=str(uuid.uuid4()),
                rule_id="aggregated_alerts",
                agent_id="multiple",
                instance_id="multiple",
                title="Multiple Alerts in Time Window",
                message=f"{len(window_alerts)} alerts in last {self.window_seconds} seconds",
                severity=AlertSeverity.MEDIUM,
                details={"individual_alerts": [a.to_dict() for a in window_alerts]}
            )

            # Clear individual alerts
            self.active_alerts.clear()

            return aggregated

        else:
            # Store individual alert
            self.active_alerts[alert.alert_id] = alert
            return alert
```

## 📊 Performance Monitoring

### Metrics Collection

```python
# Comprehensive metrics collection
async def collect_performance_metrics():
    """Collect performance metrics from all instances"""

    async with registry.db.get_connection() as conn:
        rows = await conn.fetch("""
            SELECT instance_id, agent_id, host
            FROM agents.instances
            WHERE status IN ('registered', 'active')
        """)

        for row in rows:
            # Collect system metrics
            system_metrics = await collect_system_metrics(row['host'])

            # Collect agent-specific metrics
            agent_metrics = await collect_agent_metrics(row['instance_id'])

            # Combine metrics
            all_metrics = {**system_metrics, **agent_metrics}

            # Store metrics
            for metric_name, value in all_metrics.items():
                await registry.record_metric(
                    row['agent_id'],
                    row['instance_id'],
                    metric_name,
                    value,
                    "percent" if "usage" in metric_name else "count" if isinstance(value, int) else "gauge"
                )

async def collect_system_metrics(host: str) -> Dict[str, float]:
    """Collect system-level metrics"""
    try:
        # CPU usage
        cpu_usage = psutil.cpu_percent(interval=1)

        # Memory usage
        memory = psutil.virtual_memory()
        memory_usage = memory.percent

        # Disk usage
        disk = psutil.disk_usage('/')
        disk_usage = disk.percent

        # Network I/O
        net = psutil.net_io_counters()
        bytes_sent = net.bytes_sent
        bytes_recv = net.bytes_recv

        return {
            "cpu_usage": cpu_usage,
            "memory_usage": memory_usage,
            "disk_usage": disk_usage,
            "network_bytes_sent": bytes_sent,
            "network_bytes_recv": bytes_recv
        }

    except Exception as e:
        logger.error(f"System metrics collection failed for {host}: {e}")
        return {}
```

### Trend Analysis and Prediction

```python
# Predictive health monitoring
class HealthPredictor:
    def __init__(self, prediction_window_minutes: int = 30):
        self.prediction_window = prediction_window_minutes * 60
        self.historical_data = {}

    async def predict_health_issues(self, instance_id: str) -> Optional[Dict[str, Any]]:
        """Predict potential health issues based on trends"""

        # Get historical health data
        history = health_history.get(instance_id, [])
        if len(history) < 10:
            return None

        # Analyze trends
        response_times = [h.response_time for h in history if h.response_time > 0]
        error_rates = [1 if h.status == HealthStatus.UNHEALTHY else 0 for h in history]

        if len(response_times) < 5:
            return None

        # Calculate trends
        response_time_trend = self._calculate_trend(response_times)
        error_rate_trend = self._calculate_trend(error_rates)

        predictions = {}

        # Predict response time issues
        if response_time_trend['slope'] > 0.01:  # Response time increasing
            time_to_threshold = self._predict_time_to_threshold(
                response_times, 2.0  # 2 second threshold
            )

            if time_to_threshold and time_to_threshold < 3600:  # Within 1 hour
                predictions['response_time_spike'] = {
                    'probability': 0.8,
                    'time_to_failure': time_to_threshold,
                    'current_trend': 'increasing'
                }

        # Predict error rate issues
        if error_rate_trend['slope'] > 0.001:  # Error rate increasing
            time_to_threshold = self._predict_time_to_threshold(
                error_rates, 0.1  # 10% threshold
            )

            if time_to_threshold and time_to_threshold < 1800:  # Within 30 minutes
                predictions['error_rate_spike'] = {
                    'probability': 0.9,
                    'time_to_failure': time_to_threshold,
                    'current_trend': 'increasing'
                }

        return predictions if predictions else None

    def _calculate_trend(self, values: List[float]) -> Dict[str, float]:
        """Calculate linear trend for values"""
        if len(values) < 2:
            return {'slope': 0, 'intercept': values[0] if values else 0}

        n = len(values)
        x = list(range(n))

        slope = ((n * sum(x[i] * values[i] for i in range(n))) -
                (sum(x) * sum(values))) / \
               ((n * sum(x[i] * x[i] for i in range(n))) -
                (sum(x) ** 2))

        intercept = (sum(values) - slope * sum(x)) / n

        return {'slope': slope, 'intercept': intercept}

    def _predict_time_to_threshold(self, values: List[float], threshold: float) -> Optional[float]:
        """Predict time to reach threshold based on current trend"""
        if len(values) < 3:
            return None

        trend = self._calculate_trend(values)
        current_value = values[-1]

        if trend['slope'] <= 0:
            return None  # Not increasing towards threshold

        if current_value >= threshold:
            return 0  # Already at or above threshold

        # Calculate time to threshold
        time_to_threshold = (threshold - current_value) / trend['slope']

        return max(0, time_to_threshold)
```

## 📈 Dashboard

### Web Dashboard Features

```python
# Web dashboard with real-time updates
from fastapi import FastAPI, WebSocket
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse

app = FastAPI(title="GroceryOptima Health Monitor")

# Dashboard routes
@app.get("/dashboard", response_class=HTMLResponse)
async def get_dashboard():
    """Serve main dashboard"""
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>GroceryOptima Health Monitor</title>
        <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    </head>
    <body>
        <div id="dashboard">
            <h1>GroceryOptima Agent Health Monitor</h1>

            <div class="metrics-grid">
                <div class="metric-card">
                    <h3>Overall Health</h3>
                    <div id="health-score">Loading...</div>
                </div>

                <div class="metric-card">
                    <h3>Active Instances</h3>
                    <div id="active-instances">Loading...</div>
                </div>

                <div class="metric-card">
                    <h3>Active Alerts</h3>
                    <div id="active-alerts">Loading...</div>
                </div>
            </div>

            <div class="charts-grid">
                <div class="chart-container">
                    <canvas id="healthChart"></canvas>
                </div>
                <div class="chart-container">
                    <canvas id="responseTimeChart"></canvas>
                </div>
            </div>

            <div class="alerts-section">
                <h2>Active Alerts</h2>
                <div id="alerts-list">Loading...</div>
            </div>
        </div>

        <script>
            // WebSocket connection for real-time updates
            const ws = new WebSocket('ws://localhost:8080/ws/dashboard');

            ws.onmessage = function(event) {
                const data = JSON.parse(event.data);
                updateDashboard(data);
            };

            function updateDashboard(data) {
                document.getElementById('health-score').textContent = data.health_score + '%';
                document.getElementById('active-instances').textContent = data.active_instances;
                document.getElementById('active-alerts').textContent = data.active_alerts;

                // Update charts
                updateHealthChart(data.health_trends);
                updateResponseTimeChart(data.response_time_trends);
                updateAlertsList(data.active_alerts_list);
            }
        </script>
    </body>
    </html>
    """

@app.websocket("/ws/dashboard")
async def dashboard_websocket(websocket: WebSocket):
    """WebSocket endpoint for real-time dashboard updates"""
    await websocket.accept()

    while True:
        try:
            # Get latest health data
            health_summary = health_monitor.get_health_summary()
            health_trends = await get_health_trends()
            response_time_trends = await get_response_time_trends()
            active_alerts = await health_monitor.get_alerts()

            # Send data to dashboard
            dashboard_data = {
                "health_score": health_summary["overall_health_score"] * 100,
                "active_instances": health_summary["total_instances"],
                "active_alerts": health_summary["active_alerts"],
                "health_trends": health_trends,
                "response_time_trends": response_time_trends,
                "active_alerts_list": [alert.to_dict() for alert in active_alerts]
            }

            await websocket.send_json(dashboard_data)

            await asyncio.sleep(5)  # Update every 5 seconds

        except Exception as e:
            logger.error(f"Dashboard WebSocket error: {e}")
            break

@app.get("/api/health/summary")
async def get_health_summary():
    """API endpoint for health summary"""
    summary = health_monitor.get_health_summary()
    return {"data": summary}

@app.get("/api/health/{instance_id}")
async def get_instance_health(instance_id: str):
    """API endpoint for instance health details"""
    metrics = await health_monitor.get_health_metrics(instance_id)
    if metrics:
        return {"data": metrics.to_dict()}
    else:
        return {"error": "Instance not found"}, 404

@app.get("/api/alerts")
async def get_alerts():
    """API endpoint for alerts"""
    alerts = await health_monitor.get_alerts()
    return {"data": [alert.to_dict() for alert in alerts]}

@app.post("/api/alerts/{alert_id}/acknowledge")
async def acknowledge_alert(alert_id: str):
    """API endpoint to acknowledge alert"""
    success = await health_monitor.acknowledge_alert(alert_id, "api_user")
    if success:
        return {"message": "Alert acknowledged"}
    else:
        return {"error": "Alert not found"}, 404
```

### Dashboard Widgets

```python
# Health overview widget
def create_health_overview_widget():
    """Create health overview dashboard widget"""
    summary = health_monitor.get_health_summary()

    widget = {
        "type": "health_overview",
        "title": "Agent Health Overview",
        "data": {
            "total_instances": summary["total_instances"],
            "healthy_instances": summary["healthy_instances"],
            "unhealthy_instances": summary["unhealthy_instances"],
            "health_percentage": summary["overall_health_score"] * 100,
            "active_alerts": summary["active_alerts"]
        },
        "charts": [
            {
                "type": "doughnut",
                "data": {
                    "labels": ["Healthy", "Unhealthy"],
                    "datasets": [{
                        "data": [
                            summary["healthy_instances"],
                            summary["unhealthy_instances"]
                        ],
                        "backgroundColor": ["#28a745", "#dc3545"]
                    }]
                }
            }
        ]
    }

    return widget

# Response time trend widget
def create_response_time_widget():
    """Create response time trend widget"""
    # Get response time data from metrics
    response_times = []

    for instance_id in health_history.keys():
        metrics = health_history[instance_id]
        if metrics:
            avg_response_time = statistics.mean([
                m.response_time for m in metrics if m.response_time > 0
            ])
            response_times.append({
                "instance_id": instance_id,
                "avg_response_time": avg_response_time
            })

    widget = {
        "type": "line_chart",
        "title": "Response Time Trends",
        "data": {
            "labels": [rt["instance_id"] for rt in response_times],
            "datasets": [{
                "label": "Average Response Time (s)",
                "data": [rt["avg_response_time"] for rt in response_times],
                "borderColor": "#007bff",
                "fill": False
            }]
        }
    }

    return widget

# Alert timeline widget
def create_alert_timeline_widget():
    """Create alert timeline widget"""
    alerts = health_monitor.alert_manager.get_alert_history(limit=50)

    # Group alerts by time
    timeline_data = {}
    for alert in alerts:
        time_key = alert.created_at.strftime("%H:%M")
        if time_key not in timeline_data:
            timeline_data[time_key] = {"critical": 0, "high": 0, "medium": 0, "low": 0}

        if alert.severity == AlertSeverity.CRITICAL:
            timeline_data[time_key]["critical"] += 1
        elif alert.severity == AlertSeverity.HIGH:
            timeline_data[time_key]["high"] += 1
        elif alert.severity == AlertSeverity.MEDIUM:
            timeline_data[time_key]["medium"] += 1
        else:
            timeline_data[time_key]["low"] += 1

    widget = {
        "type": "stacked_bar_chart",
        "title": "Alert Timeline",
        "data": {
            "labels": list(timeline_data.keys()),
            "datasets": [
                {
                    "label": "Critical",
                    "data": [timeline_data[t]["critical"] for t in timeline_data],
                    "backgroundColor": "#dc3545"
                },
                {
                    "label": "High",
                    "data": [timeline_data[t]["high"] for t in timeline_data],
                    "backgroundColor": "#fd7e14"
                },
                {
                    "label": "Medium",
                    "data": [timeline_data[t]["medium"] for t in timeline_data],
                    "backgroundColor": "#ffc107"
                },
                {
                    "label": "Low",
                    "data": [timeline_data[t]["low"] for t in timeline_data],
                    "backgroundColor": "#28a745"
                }
            ]
        }
    }

    return widget
```

## ⚙️ Configuration

### Environment Variables

```bash
# Core Settings
export HEALTH_MONITOR_ENV="production"
export HEALTH_MONITOR_LOG_LEVEL="INFO"
export HEALTH_MONITOR_INTERVAL="30"

# Health Check Settings
export HEALTH_CHECK_ENABLED="true"
export HEALTH_CHECK_TIMEOUT="10.0"
export HEALTH_CHECK_INTERVAL="30"

# Recovery Settings
export AUTO_RECOVERY_ENABLED="true"
export RECOVERY_MAX_RETRIES="3"
export RECOVERY_RETRY_DELAY="30"

# Alert Settings
export ALERTING_ENABLED="true"
export EMAIL_ALERTS_ENABLED="true"
export EMAIL_RECIPIENTS="admin@groceryoptima.com,devops@groceryoptima.com"
export SLACK_ALERTS_ENABLED="true"
export SLACK_WEBHOOK_URL="https://hooks.slack.com/services/..."

# Performance Monitoring
export PERFORMANCE_MONITORING="true"
export METRICS_INTERVAL="60"
export PREDICTIVE_MONITORING="true"

# Dashboard Settings
export DASHBOARD_ENABLED="true"
export DASHBOARD_PORT="8080"
export API_ENABLED="true"
export API_PORT="8081"

# Integration Settings
export AGENT_REGISTRY_ENDPOINT="http://localhost:8080"
export AGENT_REGISTRY_API_KEY="registry_key"

# Security Settings
export AUTH_ENABLED="true"
export ENCRYPTION_ENABLED="true"
export ENCRYPTION_KEY="your_encryption_key"
```

### Configuration File

```python
from agents.agent_health_monitoring.config import AgentHealthMonitoringConfig

config = AgentHealthMonitoringConfig(
    # System settings
    system_name="GroceryOptima Health Monitor",
    version="1.0.0",
    environment="production",
    log_level="INFO",

    # Health check configuration
    health_check=HealthCheckConfig(
        enabled=True,
        check_interval_seconds=30,
        timeout_seconds=10.0,
        max_concurrent_checks=50,
        healthy_threshold=2,
        unhealthy_threshold=3,
        default_configs={
            "orchestration": {
                "strategy": "http",
                "endpoint_path": "/health",
                "timeout_seconds": 15.0,
                "critical": True
            },
            "item_parser": {
                "strategy": "http",
                "endpoint_path": "/health",
                "timeout_seconds": 10.0,
                "expected_response_pattern": "healthy"
            }
        }
    ),

    # Recovery configuration
    recovery=RecoveryConfig(
        enabled=True,
        auto_recovery=True,
        max_concurrent_recoveries=5,
        enable_circuit_breaker=True,
        agent_strategies={
            "orchestration": {
                "strategy": "failover",
                "max_retry_attempts": 3,
                "priority": "critical"
            },
            "item_parser": {
                "strategy": "restart",
                "max_retry_attempts": 5,
                "graceful_shutdown": True
            }
        }
    ),

    # Alert configuration
    alerting=AlertConfig(
        enabled=True,
        alert_aggregation=AlertAggregation.AGENT_LEVEL,
        notification_channels=["email", "slack"],
        email_enabled=True,
        email_recipients=["admin@groceryoptima.com"],
        slack_enabled=True,
        slack_webhook_url="https://hooks.slack.com/services/...",
        alert_rules={
            "agent_unhealthy": {
                "name": "Agent Unhealthy",
                "severity": "high",
                "condition": {"health_status": "unhealthy"},
                "channels": ["email", "slack"],
                "cooldown_seconds": 300
            }
        }
    ),

    # Performance configuration
    performance=PerformanceConfig(
        enabled=True,
        metrics_collection_interval_seconds=60,
        response_time_warning_threshold=2.0,
        error_rate_warning_threshold=0.05,
        enable_predictive_monitoring=True
    ),

    # Dashboard configuration
    dashboard=DashboardConfig(
        enabled=True,
        web_dashboard_enabled=True,
        web_dashboard_port=8080,
        api_enabled=True,
        api_port=8081,
        enable_metrics_export=True
    )
)
```

## 💡 Examples

### Complete Health Monitoring Setup

```python
async def setup_complete_health_monitoring():
    """Set up complete health monitoring system"""

    # Create configuration
    config = AgentHealthMonitoringConfig(
        system_name="GroceryOptima Health Monitor",
        environment="production",
        health_check=HealthCheckConfig(
            enabled=True,
            check_interval_seconds=30,
            timeout_seconds=10.0
        ),
        recovery=RecoveryConfig(
            enabled=True,
            auto_recovery=True,
            enable_circuit_breaker=True
        ),
        alerting=AlertConfig(
            enabled=True,
            notification_channels=["email", "slack"],
            email_enabled=True,
            email_recipients=["admin@groceryoptima.com"]
        )
    )

    # Create agent registry
    registry = AgentRegistry({
        'db_host': 'localhost',
        'db_name': 'groceryoptima',
        'db_user': 'groceryoptima_user',
        'db_password': 'secure_password'
    })

    # Create health monitor
    health_monitor = HealthMonitor(registry, config.__dict__)

    # Initialize system
    await registry.initialize()
    await health_monitor.initialize()

    print("Health monitoring system initialized")

    try:
        # Register agents
        await setup_agent_registration(registry)

        # Start monitoring (runs in background)
        print("Monitoring active...")

        # Keep system running
        while True:
            await asyncio.sleep(60)

            # Print status
            summary = health_monitor.get_health_summary()
            print(f"Health Score: {summary['overall_health_score']:.1%}")
            print(f"Active Instances: {summary['total_instances']}")
            print(f"Active Alerts: {summary['active_alerts']}")

    finally:
        await health_monitor.close()
        await registry.close()

async def setup_agent_registration(registry):
    """Set up agent registration for monitoring"""

    # Register orchestration agent
    orch_metadata = AgentMetadata(
        agent_id="orchestration-agent",
        name="Orchestration Agent",
        type=AgentType.ORCHESTRATION,
        version="1.0.0",
        description="Master workflow coordinator",
        capabilities=["orchestration", "workflow_management"],
        endpoints={"api": "/api/v1", "health": "/health"},
        configuration={"timeout": 300, "max_concurrent_workflows": 50}
    )

    orch_instance = AgentInstance(
        instance_id="orchestration-001",
        agent_id="orchestration-agent",
        host="localhost",
        port=8000,
        api_key="orchestration_key",
        status=AgentStatus.ACTIVE
    )

    await registry.register_agent(orch_metadata, orch_instance)

    # Register other agents
    agents = [
        ("item-parser", 8001, ["item_parsing", "nlp_processing"]),
        ("catalog-matching", 8002, ["catalog_matching", "product_matching"]),
        ("price-availability", 8003, ["price_availability", "pricing"]),
        ("routing-cost", 8004, ["routing_cost", "route_optimization"]),
        ("multi-store-optimization", 8005, ["multi_store_optimization", "analytics"]),
        ("store-integration", 8006, ["store_integration", "cart_management"])
    ]

    for agent_id, port, capabilities in agents:
        metadata = AgentMetadata(
            agent_id=f"{agent_id}-agent",
            name=f"{agent_id.replace('-', ' ').title()} Agent",
            type=AgentType.SPECIALIZED,
            version="1.0.0",
            description=f"{agent_id} service for grocery optimization",
            capabilities=capabilities,
            endpoints={"api": "/api/v1", "health": "/health"},
            configuration={"timeout": 30, "max_batch_size": 100}
        )

        instance = AgentInstance(
            instance_id=f"{agent_id}-001",
            agent_id=f"{agent_id}-agent",
            host="localhost",
            port=port,
            api_key=f"{agent_id}_key",
            status=AgentStatus.ACTIVE
        )

        await registry.register_agent(metadata, instance)

    print("All agents registered for health monitoring")
```

### Real-Time Alert Response System

```python
async def real_time_alert_response():
    """Demonstrate real-time alert response system"""

    await health_monitor.initialize()

    try:
        # Create critical alert rule
        critical_rule = AlertRule(
            rule_id="critical_agent_failure",
            name="Critical Agent Failure",
            description="Critical agent completely failed",
            severity=AlertSeverity.CRITICAL,
            condition={"health_status": "unhealthy", "consecutive_failures": {"gte": 5}},
            channels=["email", "slack", "sms"],
            cooldown_seconds=60
        )

        # Simulate agent failure
        instance_id = "item-parser-001"

        # Force multiple health check failures
        for i in range(6):
            result = HealthCheckResult(
                instance_id=instance_id,
                agent_id="item-parser-agent",
                status=HealthStatus.UNHEALTHY,
                response_time=5.0,
                error_message=f"Simulated failure {i+1}"
            )

            health_monitor.health_history[instance_id].append(result)

        # Check should trigger critical alert
        health_status = health_monitor._calculate_health_status(
            instance_id, HealthCheckConfiguration()
        )

        if health_status == HealthStatus.UNHEALTHY:
            # Create critical alert
            alert_id = await health_monitor.alert_manager.create_alert(
                critical_rule,
                "item-parser-agent",
                instance_id,
                "CRITICAL: Item Parser Agent Failed",
                "Item parser agent has failed 6 consecutive health checks",
                details={
                    "consecutive_failures": 6,
                    "last_error": "Simulated failure 6",
                    "impact": "Grocery list parsing unavailable"
                }
            )

            print(f"Critical alert created: {alert_id}")

            # Simulate alert acknowledgment
            acknowledged = await health_monitor.acknowledge_alert(alert_id, "admin_user")
            print(f"Alert acknowledged: {acknowledged}")

            # Trigger recovery
            recovery_config = RecoveryConfiguration(
                strategy=RecoveryStrategy.FAILOVER,
                max_retry_attempts=3,
                retry_delay_seconds=30
            )

            success = await health_monitor.recovery_manager.execute_recovery(
                "item-parser-agent", instance_id,
                "Critical failure", recovery_config
            )

            print(f"Recovery initiated: {success}")

        print("Real-time alert response demonstration completed")

    finally:
        await health_monitor.close()
```

### Predictive Health Analytics

```python
async def predictive_health_analytics():
    """Demonstrate predictive health analytics"""

    await health_monitor.initialize()

    try:
        # Create predictor
        predictor = HealthPredictor(prediction_window_minutes=30)

        # Simulate historical health data with increasing response times
        instance_id = "predictive-test-instance"
        base_response_time = 0.5

        for i in range(20):
            response_time = base_response_time + (i * 0.1)  # Gradually increasing
            result = HealthCheckResult(
                instance_id=instance_id,
                agent_id="test-agent",
                status=HealthStatus.HEALTHY if response_time < 2.0 else HealthStatus.DEGRADED,
                response_time=response_time,
                details={"check_number": i}
            )

            health_monitor.health_history[instance_id].append(result)

        # Make prediction
        prediction = await predictor.predict_health_issues(instance_id)

        if prediction:
            print("Health Prediction Results:")
            for issue_type, details in prediction.items():
                print(f"  {issue_type}:")
                print(f"    Probability: {details['probability']:.1%}")
                print(f"    Time to Failure: {details['time_to_failure']:.0f} seconds")
                print(f"    Trend: {details['current_trend']}")

                if details['time_to_failure'] < 1800:  # Less than 30 minutes
                    # Create predictive alert
                    alert_id = await health_monitor.alert_manager.create_alert(
                        AlertRule(
                            rule_id="predictive_failure",
                            name="Predictive Failure Warning",
                            description="Predicted failure based on trend analysis",
                            severity=AlertSeverity.MEDIUM
                        ),
                        "test-agent",
                        instance_id,
                        f"Predictive Alert: {issue_type.replace('_', ' ').title()}",
                        f"System predicts {issue_type} within {details['time_to_failure']:.0f} seconds",
                        details={
                            "prediction": details,
                            "recommendation": "Consider proactive maintenance"
                        }
                    )

                    print(f"  Predictive alert created: {alert_id}")
        else:
            print("No health issues predicted")

        print("Predictive health analytics demonstration completed")

    finally:
        await health_monitor.close()
```

### Multi-Channel Notification System

```python
async def multi_channel_notification_demo():
    """Demonstrate multi-channel notification system"""

    await health_monitor.initialize()

    try:
        # Register notification channels
        async def email_handler(alert):
            print(f"📧 EMAIL: {alert.title} - {alert.message}")

        async def slack_handler(alert):
            print(f"💬 SLACK: {alert.title} - {alert.message}")

        async def sms_handler(alert):
            print(f"📱 SMS: {alert.title} - {alert.message}")

        async def webhook_handler(alert):
            print(f"🔗 WEBHOOK: {alert.title} - {alert.message}")

        health_monitor.alert_manager.register_notification_channel("email", email_handler)
        health_monitor.alert_manager.register_notification_channel("slack", slack_handler)
        health_monitor.alert_manager.register_notification_channel("sms", sms_handler)
        health_monitor.alert_manager.register_notification_channel("webhook", webhook_handler)

        # Create alerts with different severities and channels
        alerts_data = [
            {
                "severity": AlertSeverity.INFO,
                "channels": ["email"],
                "title": "System Startup",
                "message": "Health monitoring system started successfully"
            },
            {
                "severity": AlertSeverity.MEDIUM,
                "channels": ["email", "slack"],
                "title": "High Response Time",
                "message": "Item parser response time above threshold"
            },
            {
                "severity": AlertSeverity.HIGH,
                "channels": ["email", "slack", "webhook"],
                "title": "Agent Degraded",
                "message": "Catalog matching agent is in degraded state"
            },
            {
                "severity": AlertSeverity.CRITICAL,
                "channels": ["email", "slack", "sms", "webhook"],
                "title": "Agent Failed",
                "message": "Price availability agent has failed"
            }
        ]

        for alert_data in alerts_data:
            rule = AlertRule(
                rule_id=f"demo_{alert_data['severity'].value}",
                name=f"Demo {alert_data['severity'].value.title()} Alert",
                description="Demo alert for testing",
                severity=alert_data["severity"],
                channels=alert_data["channels"],
                cooldown_seconds=60
            )

            alert_id = await health_monitor.alert_manager.create_alert(
                rule,
                "demo-agent",
                "demo-instance",
                alert_data["title"],
                alert_data["message"],
                details={"demo": True, "channels": alert_data["channels"]}
            )

            print(f"Created {alert_data['severity'].value} alert: {alert_id}")

            # Small delay between alerts
            await asyncio.sleep(0.1)

        # Wait for notifications to be processed
        await asyncio.sleep(1)

        print(f"\nTotal active alerts: {len(health_monitor.alert_manager.active_alerts)}")

        print("Multi-channel notification demonstration completed")

    finally:
        await health_monitor.close()
```

## 🎯 Best Practices

### Health Check Design

1. **Multiple Health Check Types**: Use HTTP, TCP, and custom checks for comprehensive monitoring
2. **Agent-Specific Checks**: Implement specialized health checks for different agent types
3. **Timeout Management**: Set appropriate timeouts to avoid blocking
4. **Retry Logic**: Implement intelligent retry mechanisms with backoff
5. **Circuit Breaker Pattern**: Prevent cascade failures during outages

### Recovery Strategy Selection

1. **Failover for Critical Services**: Use failover for orchestration and critical agents
2. **Restart for Stateless Services**: Use restart for stateless agents like parsers
3. **Scale-Up for High Load**: Use scale-up for agents experiencing high load
4. **Load Shedding for Resource Issues**: Use load shedding when resources are constrained
5. **Graceful Degradation for Non-Critical**: Use degradation for non-essential features

### Alert Management

1. **Severity-Based Escalation**: Use appropriate severity levels and escalation paths
2. **Alert Aggregation**: Prevent alert storms with intelligent aggregation
3. **Multi-Channel Notifications**: Use multiple channels for different severity levels
4. **Cooldown Periods**: Implement cooldowns to prevent alert fatigue
5. **Auto-Resolution**: Automatically resolve alerts when conditions improve

### Performance Optimization

1. **Asynchronous Operations**: Use async/await for non-blocking operations
2. **Connection Pooling**: Pool database and HTTP connections
3. **Batch Operations**: Batch database operations for efficiency
4. **Caching Strategy**: Cache frequently accessed data
5. **Resource Limits**: Set appropriate limits for concurrent operations

### Monitoring and Analytics

1. **Comprehensive Metrics**: Track all relevant performance and health metrics
2. **Trend Analysis**: Analyze trends for capacity planning and optimization
3. **Predictive Analytics**: Use machine learning for failure prediction
4. **Real-Time Dashboards**: Provide real-time visibility into system health
5. **Historical Analysis**: Maintain historical data for trend analysis

### Integration Best Practices

1. **MCP Protocol Integration**: Use MCP for standardized agent communication
2. **RESTful APIs**: Provide REST APIs for external system integration
3. **WebSocket Support**: Use WebSockets for real-time dashboard updates
4. **Authentication**: Implement proper authentication and authorization
5. **Rate Limiting**: Protect APIs from excessive requests

## 🔍 Troubleshooting

### Common Issues

**Health Check Failures**
```python
# Diagnose health check issues
async def diagnose_health_check_issues():
    """Diagnose health check failures"""

    # Check health check executor
    if not health_monitor.health_check_executor.session:
        print("❌ Health check executor not initialized")
        return

    # Check agent instances
    instances = await registry.get_agent_instances()
    print(f"Found {len(instances)} instances")

    for instance in instances:
        # Force health check
        result = await health_monitor.force_health_check(instance.instance_id)

        if result:
            print(f"✅ {instance.instance_id}: {result.status.value}")
        else:
            print(f"❌ {instance.instance_id}: Health check failed")

            # Check instance configuration
            print(f"   Host: {instance.host}:{instance.port}")
            print(f"   Status: {instance.status.value}")
            print(f"   API Key: {'Set' if instance.api_key else 'Not set'}")

    # Check health check configurations
    for agent_type, config in health_monitor.health_check_configs.items():
        print(f"Health check config for {agent_type}:")
        print(f"  Strategy: {config.strategy}")
        print(f"  Endpoint: {config.endpoint_path}")
        print(f"  Timeout: {config.timeout_seconds}s")
```

**Recovery Failures**
```python
# Diagnose recovery issues
async def diagnose_recovery_issues():
    """Diagnose recovery mechanism failures"""

    # Check recovery manager state
    recovery_attempts = health_monitor.recovery_manager.recovery_attempts
    if recovery_attempts:
        print("Recent recovery attempts:")
        for instance_id, attempts in recovery_attempts.items():
            print(f"  {instance_id}: {attempts} attempts")

    # Check circuit breaker state
    for agent_id in ["orchestration-agent", "item-parser-agent"]:
        is_open = health_monitor.recovery_manager._is_circuit_breaker_open(agent_id)
        if is_open:
            print(f"⚠️  Circuit breaker open for {agent_id}")

    # Test manual recovery
    recovery_config = RecoveryConfiguration(
        strategy=RecoveryStrategy.RESTART,
        max_retry_attempts=1,
        retry_delay_seconds=5
    )

    instance_id = "item-parser-001"
    success = await health_monitor.recovery_manager.execute_recovery(
        "item-parser-agent", instance_id,
        "Manual recovery test", recovery_config
    )

    print(f"Manual recovery test: {'Success' if success else 'Failed'}")
```

**Alert System Issues**
```python
# Diagnose alert system issues
async def diagnose_alert_issues():
    """Diagnose alert system problems"""

    # Check active alerts
    alerts = await health_monitor.get_alerts()
    print(f"Active alerts: {len(alerts)}")

    for alert in alerts:
        print(f"  {alert.alert_id}: {alert.title} ({alert.severity.value})")

    # Check alert rules
    rule_count = len(health_monitor.alert_manager.alert_rules)
    print(f"Alert rules configured: {rule_count}")

    # Test alert creation
    test_alert_id = await health_monitor.alert_manager.create_alert(
        AlertRule(
            rule_id="test_rule",
            name="Test Rule",
            description="Test alert rule",
            severity=AlertSeverity.INFO,
            channels=["email"]
        ),
        "test-agent",
        "test-instance",
        "Test Alert",
        "This is a test alert"
    )

    if test_alert_id:
        print(f"✅ Test alert created: {test_alert_id}")

        # Clean up test alert
        success = await health_monitor.alert_manager.resolve_alert(test_alert_id)
        print(f"✅ Test alert resolved: {success}")
    else:
        print("❌ Test alert creation failed")
```

**Performance Issues**
```python
# Diagnose performance issues
async def diagnose_performance_issues():
    """Diagnose performance problems"""

    # Check health check performance
    total_checks = sum(len(history) for history in health_monitor.health_history.values())
    print(f"Total health checks performed: {total_checks}")

    # Calculate average response time
    response_times = []
    for history in health_monitor.health_history.values():
        response_times.extend([h.response_time for h in history if h.response_time > 0])

    if response_times:
        avg_response_time = statistics.mean(response_times)
        print(f"Average health check response time: {avg_response_time:.3f}s")

        if avg_response_time > 2.0:
            print("⚠️  Health check response time is high")

    # Check concurrent operations
    if health_monitor.config.get('max_concurrent_checks', 50) < 10:
        print("⚠️  Low concurrent check limit may impact performance")

    # Check database performance
    try:
        start_time = time.time()
        instances = await registry.get_agent_instances()
        db_query_time = time.time() - start_time

        print(f"Database query time: {db_query_time:.3f}s")

        if db_query_time > 1.0:
            print("⚠️  Database query performance is slow")

    except Exception as e:
        print(f"❌ Database performance check failed: {e}")
```

**Integration Issues**
```python
# Diagnose integration issues
async def diagnose_integration_issues():
    """Diagnose integration problems"""

    # Check agent registry integration
    try:
        agents = await registry.discover_agents()
        print(f"✅ Agent registry integration: {len(agents)} agents discovered")
    except Exception as e:
        print(f"❌ Agent registry integration failed: {e}")

    # Check MCP communication
    try:
        response = await registry.register_agent_handler({
            "method": "register_agent",
            "params": {
                "agent_id": "integration-test-agent",
                "name": "Integration Test",
                "type": "SPECIALIZED",
                "version": "1.0.0",
                "capabilities": ["test"],
                "host": "localhost",
                "port": 9999
            }
        })

        if response.get('success'):
            print("✅ MCP communication working")

            # Clean up test agent
            await registry.unregister_agent("integration-test-agent")
        else:
            print(f"❌ MCP communication failed: {response}")

    except Exception as e:
        print(f"❌ MCP communication error: {e}")

    # Check notification channels
    try:
        test_alert = await health_monitor.alert_manager.create_alert(
            AlertRule(
                rule_id="integration_test",
                name="Integration Test",
                description="Test notification channels",
                severity=AlertSeverity.INFO,
                channels=["email"]  # Test with email only
            ),
            "test-agent",
            "test-instance",
            "Integration Test Alert",
            "Testing notification channels"
        )

        if test_alert:
            print("✅ Notification system working")

            # Clean up
            await health_monitor.alert_manager.resolve_alert(test_alert)
        else:
            print("❌ Notification system failed")

    except Exception as e:
        print(f"❌ Notification system error: {e}")
```

## 📈 Metrics and Analytics

### Key Metrics

```python
# Query key performance metrics
async def get_performance_metrics():
    """Get comprehensive performance metrics"""

    metrics = {
        "health_metrics": {
            "total_instances": 0,
            "healthy_instances": 0,
            "unhealthy_instances": 0,
            "overall_health_score": 0.0
        },
        "performance_metrics": {
            "avg_response_time": 0.0,
            "p95_response_time": 0.0,
            "error_rate": 0.0,
            "throughput": 0.0
        },
        "recovery_metrics": {
            "total_recoveries": 0,
            "successful_recoveries": 0,
            "failed_recoveries": 0,
            "avg_recovery_time": 0.0
        },
        "alert_metrics": {
            "active_alerts": 0,
            "total_alerts_today": 0,
            "alerts_by_severity": {},
            "avg_alert_resolution_time": 0.0
        }
    }

    # Calculate health metrics
    summary = health_monitor.get_health_summary()
    metrics["health_metrics"] = summary

    # Calculate performance metrics
    response_times = []
    error_count = 0
    total_checks = 0

    for history in health_monitor.health_history.values():
        for check in history:
            if check.response_time > 0:
                response_times.append(check.response_time)
            if check.status == HealthStatus.UNHEALTHY:
                error_count += 1
            total_checks += 1

    if response_times:
        metrics["performance_metrics"]["avg_response_time"] = statistics.mean(response_times)
        metrics["performance_metrics"]["p95_response_time"] = statistics.quantiles(response_times, n=20)[18]  # 95th percentile

    if total_checks > 0:
        metrics["performance_metrics"]["error_rate"] = error_count / total_checks

    # Calculate alert metrics
    alerts = await health_monitor.get_alerts()
    metrics["alert_metrics"]["active_alerts"] = len(alerts)

    # Calculate alerts by severity
    severity_counts = {}
    for alert in alerts:
        severity = alert.severity.value
        severity_counts[severity] = severity_counts.get(severity, 0) + 1

    metrics["alert_metrics"]["alerts_by_severity"] = severity_counts

    return metrics

# Generate performance report
async def generate_performance_report():
    """Generate comprehensive performance report"""

    metrics = await get_performance_metrics()

    report = {
        "timestamp": datetime.utcnow().isoformat(),
        "period": "last_24_hours",
        "summary": {
            "overall_health": "Good" if metrics["health_metrics"]["overall_health_score"] > 0.95 else "Needs Attention",
            "total_instances": metrics["health_metrics"]["total_instances"],
            "active_alerts": metrics["alert_metrics"]["active_alerts"]
        },
        "health_breakdown": metrics["health_metrics"],
        "performance_breakdown": metrics["performance_metrics"],
        "alert_breakdown": metrics["alert_metrics"],
        "recommendations": []
    }

    # Generate recommendations
    if metrics["performance_metrics"]["avg_response_time"] > 2.0:
        report["recommendations"].append({
            "priority": "high",
            "category": "performance",
            "recommendation": "Average response time is high. Consider optimizing agent implementations."
        })

    if metrics["performance_metrics"]["error_rate"] > 0.05:
        report["recommendations"].append({
            "priority": "high",
            "category": "reliability",
            "recommendation": "Error rate is elevated. Investigate recent failures and implement fixes."
        })

    if metrics["health_metrics"]["overall_health_score"] < 0.9:
        report["recommendations"].append({
            "priority": "medium",
            "category": "health",
            "recommendation": "Overall system health is degraded. Check individual agent health status."
        })

    if metrics["alert_metrics"]["active_alerts"] > 10:
        report["recommendations"].append({
            "priority": "high",
            "category": "alerts",
            "recommendation": "High number of active alerts. Review and resolve outstanding issues."
        })

    return report
```

## 🔄 Integration with GroceryOptima

### Complete System Integration

```python
async def integrate_with_groceryoptima():
    """Complete integration with GroceryOptima system"""

    # Initialize health monitoring
    config = AgentHealthMonitoringConfig(
        system_name="GroceryOptima Health Monitor",
        environment="production",
        health_check=HealthCheckConfig(
            enabled=True,
            check_interval_seconds=30,
            timeout_seconds=10.0
        ),
        recovery=RecoveryConfig(
            enabled=True,
            auto_recovery=True,
            enable_circuit_breaker=True
        ),
        alerting=AlertConfig(
            enabled=True,
            notification_channels=["email", "slack"],
            email_enabled=True,
            email_recipients=["ops@groceryoptima.com"]
        ),
        dashboard=DashboardConfig(
            enabled=True,
            web_dashboard_enabled=True,
            api_enabled=True
        )
    )

    # Create registry and health monitor
    registry = AgentRegistry({
        'db_host': os.getenv('DB_HOST', 'localhost'),
        'db_name': os.getenv('DB_NAME', 'groceryoptima'),
        'db_user': os.getenv('DB_USER', 'groceryoptima_user'),
        'db_password': os.getenv('DB_PASSWORD')
    })

    health_monitor = HealthMonitor(registry, config.__dict__)

    # Initialize systems
    await registry.initialize()
    await health_monitor.initialize()

    print("GroceryOptima Health Monitoring System initialized")

    try:
        # Integration steps:

        # 1. Register all GroceryOptima agents
        groceryoptima_agents = [
            {
                "id": "orchestration",
                "name": "Orchestration Agent",
                "port": 8000,
                "capabilities": ["orchestration", "workflow_management"],
                "critical": True
            },
            {
                "id": "item-parser",
                "name": "Item Parser Agent",
                "port": 8001,
                "capabilities": ["item_parsing", "nlp_processing"],
                "critical": True
            },
            {
                "id": "catalog-matching",
                "name": "Catalog Matching Agent",
                "port": 8002,
                "capabilities": ["catalog_matching", "product_matching"],
                "critical": True
            },
            {
                "id": "price-availability",
                "name": "Price & Availability Agent",
                "port": 8003,
                "capabilities": ["price_availability", "pricing"],
                "critical": False
            },
            {
                "id": "routing-cost",
                "name": "Routing & Cost Agent",
                "port": 8004,
                "capabilities": ["routing_cost", "route_optimization"],
                "critical": False
            },
            {
                "id": "multi-store-optimization",
                "name": "Multi-Store Optimization Agent",
                "port": 8005,
                "capabilities": ["multi_store_optimization", "analytics"],
                "critical": False
            },
            {
                "id": "store-integration",
                "name": "Store Integration Agent",
                "port": 8006,
                "capabilities": ["store_integration", "cart_management"],
                "critical": False
            }
        ]

        for agent_config in groceryoptima_agents:
            metadata = AgentMetadata(
                agent_id=f"{agent_config['id']}-agent",
                name=agent_config['name'],
                type=AgentType.ORCHESTRATION if agent_config['id'] == 'orchestration' else AgentType.SPECIALIZED,
                version="1.0.0",
                description=f"{agent_config['name']} for GroceryOptima",
                capabilities=agent_config['capabilities'],
                endpoints={"api": "/api/v1", "health": "/health", "metrics": "/metrics"},
                configuration={
                    "timeout": 30,
                    "critical": agent_config['critical'],
                    "max_connections": 1000 if agent_config['critical'] else 100
                },
                tags=["groceryoptima", "production"] + (["critical"] if agent_config['critical'] else [])
            )

            instance = AgentInstance(
                instance_id=f"{agent_config['id']}-001",
                agent_id=f"{agent_config['id']}-agent",
                host=os.getenv(f"{agent_config['id'].upper()}_HOST", "localhost"),
                port=agent_config['port'],
                protocol="https",
                api_key=os.getenv(f"{agent_config['id'].upper()}_API_KEY", f"{agent_config['id']}_key"),
                status=AgentStatus.ACTIVE,
                health_status=HealthStatus.HEALTHY
            )

            success = await registry.register_agent(metadata, instance)
            print(f"Registered {agent_config['id']}: {success}")

        # 2. Configure health checks for each agent type
        health_monitor.health_check_configs = {
            "orchestration": HealthCheckConfiguration(
                strategy=HealthCheckStrategy.HTTP,
                endpoint_path="/health",
                timeout_seconds=15.0,
                interval_seconds=30,
                critical=True
            ),
            "item_parser": HealthCheckConfiguration(
                strategy=HealthCheckStrategy.HTTP,
                endpoint_path="/health",
                timeout_seconds=10.0,
                interval_seconds=60
            ),
            "catalog_matching": HealthCheckConfiguration(
                strategy=HealthCheckStrategy.HTTP,
                endpoint_path="/health",
                timeout_seconds=12.0,
                interval_seconds=45
            ),
            "price_availability": HealthCheckConfiguration(
                strategy=HealthCheckStrategy.TCP,
                timeout_seconds=8.0,
                interval_seconds=30
            ),
            "routing_cost": HealthCheckConfiguration(
                strategy=HealthCheckStrategy.HTTP,
                endpoint_path="/health",
                timeout_seconds=10.0,
                interval_seconds=60
            ),
            "multi_store_optimization": HealthCheckConfiguration(
                strategy=HealthCheckStrategy.HTTP,
                endpoint_path="/health",
                timeout_seconds=15.0,
                interval_seconds=90
            ),
            "store_integration": HealthCheckConfiguration(
                strategy=HealthCheckStrategy.HTTP,
                endpoint_path="/health",
                timeout_seconds=12.0,
                interval_seconds=45
            )
        }

        # 3. Configure recovery strategies
        health_monitor.recovery_configs = {
            "orchestration": RecoveryConfiguration(
                strategy=RecoveryStrategy.FAILOVER,
                max_retry_attempts=3,
                retry_delay_seconds=30,
                enable_circuit_breaker=True
            ),
            "item_parser": RecoveryConfiguration(
                strategy=RecoveryStrategy.RESTART,
                max_retry_attempts=5,
                retry_delay_seconds=15
            ),
            "catalog_matching": RecoveryConfiguration(
                strategy=RecoveryStrategy.RESTART,
                max_retry_attempts=3,
                retry_delay_seconds=20
            ),
            "price_availability": RecoveryConfiguration(
                strategy=RecoveryStrategy.SCALE_UP,
                max_retry_attempts=2,
                retry_delay_seconds=30
            ),
            "routing_cost": RecoveryConfiguration(
                strategy=RecoveryStrategy.RESTART,
                max_retry_attempts=3,
                retry_delay_seconds=25
            ),
            "multi_store_optimization": RecoveryConfiguration(
                strategy=RecoveryStrategy.LOAD_SHEDDING,
                max_retry_attempts=2,
                retry_delay_seconds=60
            ),
            "store_integration": RecoveryConfiguration(
                strategy=RecoveryStrategy.GRACEFUL_DEGRADATION,
                max_retry_attempts=3,
                retry_delay_seconds=30
            )
        }

        # 4. Configure alert rules
        health_monitor.alert_manager.alert_rules = {
            "critical_agent_failure": AlertRule(
                rule_id="critical_agent_failure",
                name="Critical Agent Failure",
                description="Critical GroceryOptima agent has failed",
                severity=AlertSeverity.CRITICAL,
                condition={"health_status": "unhealthy", "critical": True},
                channels=["email", "slack", "sms"],
                cooldown_seconds=60
            ),
            "agent_degraded": AlertRule(
                rule_id="agent_degraded",
                name="Agent Degraded",
                description="Agent is in degraded state",
                severity=AlertSeverity.MEDIUM,
                condition={"health_status": "degraded"},
                channels=["email", "slack"],
                cooldown_seconds=300
            ),
            "high_error_rate": AlertRule(
                rule_id="high_error_rate",
                name="High Error Rate",
                description="Agent has high error rate",
                severity=AlertSeverity.HIGH,
                condition={"error_rate": {"gt": 0.1}},
                channels=["email", "slack"],
                cooldown_seconds=300
            ),
            "workflow_impact": AlertRule(
                rule_id="workflow_impact",
                name="Workflow Impact",
                description="Agent failure impacting workflows",
                severity=AlertSeverity.HIGH,
                condition={"active_workflows": {"gt": 0}, "health_status": "unhealthy"},
                channels=["email", "slack"],
                cooldown_seconds=180
            )
        }

        print("GroceryOptima Health Monitoring System fully configured")

        # 5. Start monitoring loop
        print("Starting continuous health monitoring...")

        # Keep system running
        while True:
            await asyncio.sleep(60)  # Check every minute

            # Print status
            summary = health_monitor.get_health_summary()
            print(f"Health Score: {summary['overall_health_score']:.1%}")
            print(f"Active Instances: {summary['total_instances']}")
            print(f"Active Alerts: {summary['active_alerts']}")

            # Check for critical issues
            if summary['overall_health_score'] < 0.5:
                print("⚠️  CRITICAL: System health is critically low!")
            elif summary['overall_health_score'] < 0.8:
                print("⚠️  WARNING: System health is degraded")

    finally:
        await health_monitor.close()
        await registry.close()
```

## 🤝 Contributing

1. **Code Standards**: Follow existing async patterns and error handling
2. **Testing**: Add comprehensive tests for new health check strategies and recovery mechanisms
3. **Documentation**: Update documentation for new features and configuration options
4. **Performance**: Consider performance impact of new monitoring features
5. **Security**: Ensure secure implementation of new notification channels and APIs
6. **Integration**: Maintain compatibility with existing agent registration system

## 📄 License

This component is part of the GroceryOptima system and follows the same license terms.

## 📞 Support

For support and questions:
- Check the troubleshooting guide above
- Review the examples and best practices
- Create an issue with detailed reproduction steps
- Contact the GroceryOptima development team

---

*Agent Health Monitoring and Automatic Recovery System v1.0.0 - Enterprise-grade monitoring and recovery for the GroceryOptima platform.* 🚀⚡📊

This comprehensive system provides production-ready health monitoring with intelligent recovery, multi-channel alerting, predictive analytics, and seamless integration with the GroceryOptima agent ecosystem. 🔄⚠️📈
