# Production Deployment Improvements (Suggestions)

This project is intentionally simple, but here are realistic improvements you can mention in interviews and implement as next steps.

## Security

- **HTTPS**: use an **ALB** with ACM certificates (or Nginx + Let's Encrypt) and redirect HTTP -> HTTPS.
- **No public SSH**: replace port 22 access with **SSM Session Manager** (preferred) or a bastion host.
- **Least privilege IAM**: scope IAM policies down by resource ARNs and tags (avoid `Resource: "*"` where possible).
- **Secrets management**: store secrets in **SSM Parameter Store** (SecureString) or **Secrets Manager**, not env vars in files.
- **System hardening**: add systemd sandboxing (ProtectSystem, ReadWritePaths) and OS patching automation.

## Reliability & Scaling

- **Auto Scaling Group**: create an AMI or user-data bootstrap, then scale behind an ALB.
- **Health checks**: ALB health checks to `/health`, plus CloudWatch Synthetics canary for external checks.
- **Graceful deploys**: blue/green or rolling deployments using CodeDeploy or a CI/CD pipeline.

## Observability

- **Structured logs**: JSON logs + correlation IDs (request IDs) for debugging.
- **Dashboards**: a CloudWatch Dashboard for CPU, memory, and request rate/errors.
- **Tracing**: OpenTelemetry + AWS X-Ray for distributed tracing.
- **Alert quality**: add alarm OK actions, composite alarms, and runbook links in alarm descriptions.

## Cost Control

- **Log retention**: set CloudWatch log retention (e.g., 1-7 days for demos).
- **Right-size instances**: use `t3.micro` or Free Tier eligible where possible.
- **Cleanup automation**: scripted teardown for SNS/Lambda/alarms/roles after demos.

