<#
Beginner-friendly cleanup helper.
Edit variables as needed before running.
#>

$ErrorActionPreference = "Stop"

$PROJECT = "aws-devops-monitoring"
$REGION = $env:AWS_REGION

Write-Host "Cleanup for project: $PROJECT (region: $REGION)"
Write-Host "This script is intentionally conservative and does not delete everything automatically."
Write-Host "Manual recommended: terminate EC2 instance first, then delete Alarm/SNS/Lambda/Rule/IAM."

Write-Host ""
Write-Host "Delete CloudWatch alarm:"
Write-Host "aws cloudwatch delete-alarms --alarm-names `"$PROJECT-cpu-high`""

Write-Host ""
Write-Host "Delete EventBridge rule + targets:"
Write-Host "aws events remove-targets --rule `"$PROJECT-alarm-state-change`" --ids 1"
Write-Host "aws events delete-rule --name `"$PROJECT-alarm-state-change`""

Write-Host ""
Write-Host "Delete Lambda:"
Write-Host "aws lambda delete-function --function-name `"$PROJECT-alarm-handler`""

Write-Host ""
Write-Host "Delete SNS topic (replace ARN):"
Write-Host "aws sns delete-topic --topic-arn <TOPIC_ARN>"

