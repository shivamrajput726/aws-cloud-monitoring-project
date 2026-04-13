# Resume Description (Copy/Paste)

## Project: AWS DevOps Monitoring System (EC2 + CloudWatch + SNS + Lambda)

- Deployed a sample Python (Flask) application on AWS EC2 and managed it as a `systemd` service for reliable startup and restarts.
- Implemented centralized logging and custom metrics by installing and configuring the Amazon CloudWatch Agent to ship application logs and publish memory utilization.
- Built proactive alerting using a CloudWatch Alarm that triggers when EC2 CPU utilization exceeds 70%, with email notifications delivered via Amazon SNS.
- Automated operational response by integrating CloudWatch Alarm state changes with EventBridge and Lambda to log alerts and optionally restart the service using AWS Systems Manager.
- Documented a beginner-friendly, CLI-driven setup and cleanup workflow with security group hardening, tagging, and cost-conscious log retention settings.

