$ErrorActionPreference = "Stop"

$PROJECT = $env:PROJECT_NAME
if (-not $PROJECT) { $PROJECT = "aws-devops-monitoring" }

$REGION = $env:AWS_REGION
if (-not $REGION) { throw "Set AWS_REGION env var (example: ap-south-1)" }

$ruleName = "$PROJECT-alarm-state-change"

aws events put-rule `
  --name $ruleName `
  --event-pattern file://infra/eventbridge/alarm-state-change-pattern.json | Out-Null

$lambdaArn = aws lambda get-function --function-name "$PROJECT-alarm-handler" --query "Configuration.FunctionArn" --output text
aws events put-targets --rule $ruleName --targets "Id"="1","Arn"="$lambdaArn" | Out-Null

$accountId = aws sts get-caller-identity --query Account --output text
try {
  aws lambda add-permission `
    --function-name "$PROJECT-alarm-handler" `
    --statement-id "AllowEventBridgeInvoke" `
    --action "lambda:InvokeFunction" `
    --principal events.amazonaws.com `
    --source-arn "arn:aws:events:$REGION:$accountId:rule/$ruleName" | Out-Null
} catch {
  Write-Host "Permission may already exist, continuing..."
}

Write-Host "EventBridge rule wired: $ruleName -> $PROJECT-alarm-handler"

