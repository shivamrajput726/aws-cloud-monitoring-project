# Step-by-step Setup (Beginner Friendly)

This guide builds a small monitoring + alerting system using AWS services while staying **Free Tier-friendly** where possible.

## What you will deploy

- EC2 (Amazon Linux 2023) runs a **Flask** app on `127.0.0.1:3000` using **Gunicorn** + **systemd**
- **Nginx** listens on **port 80** and reverse-proxies to the app
- **CloudWatch Agent** ships app logs and publishes memory metrics
- **CloudWatch Alarm** triggers when **CPUUtilization > 70%**
- **SNS** sends email notifications
- **EventBridge + Lambda** reacts to alarm state changes (logs alert, optional service restart via SSM)

## 0) Prerequisites (local machine)

1. AWS account (free)
2. AWS CLI v2 installed
3. `aws configure` set up (or use a named profile)
4. Choose a region (example: `ap-south-1`)

Quick check:
```powershell
$env:AWS_REGION="ap-south-1"
aws sts get-caller-identity
```

## 1) Create an IAM role for the EC2 instance (CloudWatch Agent + SSM)

Why:
- CloudWatch Agent needs permission to push logs/metrics
- SSM is used if you enable Lambda to restart the service (optional but recommended)

```powershell
$PROJECT = "aws-devops-monitoring"

aws iam create-role `
  --role-name "$PROJECT-ec2-role" `
  --assume-role-policy-document file://infra/iam/ec2-trust-policy.json

aws iam attach-role-policy `
  --role-name "$PROJECT-ec2-role" `
  --policy-arn arn:aws:iam::aws:policy/CloudWatchAgentServerPolicy

aws iam attach-role-policy `
  --role-name "$PROJECT-ec2-role" `
  --policy-arn arn:aws:iam::aws:policy/AmazonSSMManagedInstanceCore

aws iam create-instance-profile --instance-profile-name "$PROJECT-ec2-profile"
aws iam add-role-to-instance-profile `
  --instance-profile-name "$PROJECT-ec2-profile" `
  --role-name "$PROJECT-ec2-role"
```

Manual note: IAM propagation can take ~1 minute.

## 2) Create a Security Group (SSH + HTTP)

Choose your IP (recommended for demos).

```powershell
$VPC_ID = (aws ec2 describe-vpcs --query "Vpcs[0].VpcId" --output text)
$MY_IP = "x.x.x.x/32"   # TODO: replace with your public IP/CIDR

$SG_ID = (aws ec2 create-security-group `
  --group-name "$PROJECT-sg" `
  --description "Security group for $PROJECT" `
  --vpc-id $VPC_ID `
  --query "GroupId" --output text)

aws ec2 authorize-security-group-ingress --group-id $SG_ID --protocol tcp --port 22 --cidr $MY_IP
aws ec2 authorize-security-group-ingress --group-id $SG_ID --protocol tcp --port 80 --cidr $MY_IP
```

Optional (debug only):
- The app binds to `127.0.0.1:3000`, so port 3000 is not reachable externally in the recommended setup.

## 3) Launch an EC2 instance

### 3.1 Get the latest Amazon Linux 2023 AMI

```powershell
$AMI_ID = (aws ssm get-parameter `
  --name "/aws/service/ami-amazon-linux-latest/al2023-ami-kernel-default-x86_64" `
  --query "Parameter.Value" --output text)
```

### 3.2 Create or reuse an EC2 key pair

Manual (Console):
- EC2 -> Key pairs -> Create key pair -> download `.pem`

CLI option (creates a local file):
```powershell
$KEY_NAME = "$PROJECT-key"
aws ec2 create-key-pair --key-name $KEY_NAME --query "KeyMaterial" --output text | Out-File -Encoding ascii "$KEY_NAME.pem"
```

### 3.3 Run the instance

```powershell
$SUBNET_ID = (aws ec2 describe-subnets --query "Subnets[0].SubnetId" --output text)

$INSTANCE_ID = (aws ec2 run-instances `
  --image-id $AMI_ID `
  --instance-type t3.micro `
  --iam-instance-profile Name="$PROJECT-ec2-profile" `
  --security-group-ids $SG_ID `
  --subnet-id $SUBNET_ID `
  --tag-specifications "ResourceType=instance,Tags=[{Key=Name,Value=$PROJECT-ec2},{Key=Project,Value=$PROJECT}]" `
  --key-name $KEY_NAME `
  --query "Instances[0].InstanceId" --output text)

aws ec2 wait instance-running --instance-ids $INSTANCE_ID
```

Get the public IP:
```powershell
$PUBLIC_IP = (aws ec2 describe-instances --instance-ids $INSTANCE_ID --query "Reservations[0].Instances[0].PublicIpAddress" --output text)
$PUBLIC_IP
```

## 4) Deploy the sample app on EC2 (systemd + Gunicorn)

SSH into the instance:
```powershell
ssh -i "$KEY_NAME.pem" ec2-user@$PUBLIC_IP
```

On the EC2 instance:
```bash
sudo dnf -y install git
git clone <YOUR_GITHUB_REPO_URL_HERE> aws-cloud-monitoring-project
cd aws-cloud-monitoring-project

sudo bash scripts/ec2/bootstrap-app.sh
```

Verify locally on the instance:
```bash
curl -s http://127.0.0.1:3000/health
sudo systemctl status sample-app --no-pager
```

## 5) Install and configure Nginx (port 80 -> 3000)

On the EC2 instance:
```bash
sudo dnf -y install nginx

sudo cp -f ec2/nginx/sample-app.conf /etc/nginx/conf.d/sample-app.conf
sudo nginx -t

sudo systemctl enable --now nginx
sudo systemctl reload nginx
```

From your laptop:
```powershell
curl http://$PUBLIC_IP/health
```

## 6) Install and configure CloudWatch Agent (memory + logs)

On the EC2 instance:
```bash
cd ~/aws-cloud-monitoring-project
sudo bash cloudwatch-agent/install-cloudwatch-agent.sh
```

What it does:
- Ships app logs from `/var/log/sample-app/app.log` to CloudWatch Logs (`/aws/devops-monitoring/sample-app`)
- Publishes memory metrics in CloudWatch Metrics (`CWAgent` namespace, `mem_used_percent`)

Manual verification (Console):
- CloudWatch -> Logs -> Log groups -> `/aws/devops-monitoring/sample-app`
- CloudWatch -> Metrics -> `CWAgent` -> `mem_used_percent`

Optional (cost control): set log retention (example 1 day)
```powershell
aws logs put-retention-policy --log-group-name "/aws/devops-monitoring/sample-app" --retention-in-days 1
```

## 7) Create SNS topic + email subscription (alarm notifications)

```powershell
$ALERT_EMAIL = "you@example.com"   # TODO: your email

$TOPIC_ARN = (aws sns create-topic --name "$PROJECT-alerts" --query "TopicArn" --output text)
aws sns subscribe --topic-arn $TOPIC_ARN --protocol email --notification-endpoint $ALERT_EMAIL
```

Manual required step:
- Confirm the SNS subscription email sent to `$ALERT_EMAIL`

## 8) Create a CloudWatch Alarm (CPU > 70%)

```powershell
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
```

## 9) Create Lambda to react to alarm state changes (log + optional restart)

### 9.1 Create Lambda role

```powershell
aws iam create-role `
  --role-name "$PROJECT-lambda-role" `
  --assume-role-policy-document file://infra/iam/lambda-trust-policy.json

aws iam put-role-policy `
  --role-name "$PROJECT-lambda-role" `
  --policy-name "$PROJECT-lambda-inline" `
  --policy-document file://infra/iam/lambda-inline-policy.json
```

### 9.2 Deploy the function

Option A (Console - simplest):
- Lambda -> Create function -> Author from scratch
- Runtime: Python 3.12
- Upload `lambda/alarm_handler.py`
- Handler: `alarm_handler.handler`
- Environment variables:
  - `PROJECT_TAG_KEY=Project`
  - `PROJECT_TAG_VALUE=aws-devops-monitoring`
  - `SERVICE_NAME=sample-app`
  - `RESTART_ENABLED=false` (set true to auto-restart the service)

Option B (CLI zip from PowerShell):
```powershell
./scripts/aws/package-lambda.ps1

$ZIP = "dist/lambda-alarm-handler.zip"
$ROLE_ARN = (aws iam get-role --role-name "$PROJECT-lambda-role" --query "Role.Arn" --output text)

aws lambda create-function `
  --function-name "$PROJECT-alarm-handler" `
  --runtime python3.12 `
  --handler alarm_handler.handler `
  --zip-file "fileb://$ZIP" `
  --role $ROLE_ARN `
  --environment "Variables={PROJECT_TAG_KEY=Project,PROJECT_TAG_VALUE=$PROJECT,SERVICE_NAME=sample-app,RESTART_ENABLED=false}"
```

## 10) Trigger Lambda on alarm changes (EventBridge rule)

```powershell
$RULE_NAME = "$PROJECT-alarm-state-change"

aws events put-rule `
  --name $RULE_NAME `
  --event-pattern file://infra/eventbridge/alarm-state-change-pattern.json

$LAMBDA_ARN = (aws lambda get-function --function-name "$PROJECT-alarm-handler" --query "Configuration.FunctionArn" --output text)
aws events put-targets --rule $RULE_NAME --targets "Id"="1","Arn"="$LAMBDA_ARN"

$ACCOUNT_ID = (aws sts get-caller-identity --query Account --output text)
aws lambda add-permission `
  --function-name "$PROJECT-alarm-handler" `
  --statement-id "AllowEventBridgeInvoke" `
  --action "lambda:InvokeFunction" `
  --principal events.amazonaws.com `
  --source-arn "arn:aws:events:$env:AWS_REGION:$ACCOUNT_ID:rule/$RULE_NAME"
```

## 11) Test the alarm (generate CPU load)

From your laptop (via Nginx on port 80):
```powershell
curl "http://$PUBLIC_IP/cpu?seconds=600"
```

Expected:
- Alarm changes state after ~10 minutes (evaluation is 2 x 5 minutes)
- SNS email is sent
- Lambda logs the alarm event in its log group

## 12) Cleanup (avoid charges)

Manual/CLI cleanup checklist:
- Terminate the EC2 instance
- Delete: CloudWatch Alarm, SNS topic/subscription, Lambda, EventBridge rule/targets
- Delete IAM roles (after detaching policies)

Helper (prints safe delete commands):
- `scripts/aws/cleanup.ps1`

