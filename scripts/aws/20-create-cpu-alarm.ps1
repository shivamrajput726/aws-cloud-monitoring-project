$ErrorActionPreference = "Stop"

$PROJECT = $env:PROJECT_NAME
if (-not $PROJECT) { $PROJECT = "aws-devops-monitoring" }

$INSTANCE_ID = $env:INSTANCE_ID
if (-not $INSTANCE_ID) { throw "Set INSTANCE_ID env var (example: i-0123456789abcdef0)" }

$TOPIC_ARN = $env:TOPIC_ARN
if (-not $TOPIC_ARN) { throw "Set TOPIC_ARN env var (SNS TopicArn)" }

aws cloudwatch put-metric-alarm `
  --alarm-name "$PROJECT-cpu-high" `
  --alarm-description "CPU > 70% on $INSTANCE_ID" `
  --namespace "AWS/EC2" `
  --metric-name "CPUUtilization" `
  --dimensions Name=InstanceId,Value=$INSTANCE_ID `
  --statistic Average `
  --period 300 `
  --evaluation-periods 2 `
  --threshold 70 `
  --comparison-operator GreaterThanThreshold `
  --treat-missing-data notBreaching `
  --alarm-actions $TOPIC_ARN

Write-Host "Created/updated alarm: $PROJECT-cpu-high"

