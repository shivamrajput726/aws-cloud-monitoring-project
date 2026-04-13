$ErrorActionPreference = "Stop"

$PROJECT = $env:PROJECT_NAME
if (-not $PROJECT) { $PROJECT = "aws-devops-monitoring" }

$ALERT_EMAIL = $env:ALERT_EMAIL
if (-not $ALERT_EMAIL) { throw "Set ALERT_EMAIL env var (example: you@example.com)" }

$topicArn = aws sns create-topic --name "$PROJECT-alerts" --query "TopicArn" --output text
aws sns subscribe --topic-arn $topicArn --protocol email --notification-endpoint $ALERT_EMAIL | Out-Null

Write-Host "SNS topic created: $topicArn"
Write-Host "Manual step: confirm the email subscription sent to $ALERT_EMAIL"

