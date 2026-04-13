$ErrorActionPreference = "Stop"

$PROJECT = $env:PROJECT_NAME
if (-not $PROJECT) { $PROJECT = "aws-devops-monitoring" }

Write-Host "Packaging Lambda..."
& (Join-Path $PSScriptRoot "package-lambda.ps1")

$zip = Resolve-Path (Join-Path (Resolve-Path (Join-Path $PSScriptRoot "..\..")) "dist\lambda-alarm-handler.zip")

Write-Host "Creating/updating Lambda role..."
try {
  aws iam create-role `
    --role-name "$PROJECT-lambda-role" `
    --assume-role-policy-document file://infra/iam/lambda-trust-policy.json | Out-Null
} catch {
  Write-Host "Role already exists, continuing..."
}

aws iam put-role-policy `
  --role-name "$PROJECT-lambda-role" `
  --policy-name "$PROJECT-lambda-inline" `
  --policy-document file://infra/iam/lambda-inline-policy.json | Out-Null

$roleArn = aws iam get-role --role-name "$PROJECT-lambda-role" --query "Role.Arn" --output text

Write-Host "Creating/updating Lambda function..."
try {
  aws lambda create-function `
    --function-name "$PROJECT-alarm-handler" `
    --runtime python3.12 `
    --handler alarm_handler.handler `
    --zip-file "fileb://$zip" `
    --role $roleArn `
    --environment "Variables={PROJECT_TAG_KEY=Project,PROJECT_TAG_VALUE=$PROJECT,SERVICE_NAME=sample-app,RESTART_ENABLED=false}" | Out-Null
} catch {
  aws lambda update-function-code `
    --function-name "$PROJECT-alarm-handler" `
    --zip-file "fileb://$zip" | Out-Null
}

Write-Host "Lambda ready: $PROJECT-alarm-handler"

