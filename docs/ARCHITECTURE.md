# Architecture (Explanation + Diagram)

## What happens end-to-end

1. A sample **Flask app** runs on **EC2** and writes logs to `/var/log/sample-app/app.log`.
2. **CloudWatch Agent** on EC2:
   - Ships the app log file to **CloudWatch Logs**
   - Publishes **memory metrics** to **CloudWatch Metrics** (namespace `CWAgent`)
3. EC2 also publishes standard metrics like **CPUUtilization** to CloudWatch (namespace `AWS/EC2`).
4. A **CloudWatch Alarm** watches `CPUUtilization` and triggers when it stays above **70%**.
5. When the alarm triggers:
   - **SNS** sends an email notification (you must confirm the subscription)
   - **EventBridge** detects the alarm state change event and triggers **Lambda**
6. **Lambda** logs the alarm event and can optionally use **SSM Run Command** to restart the app service.

## Diagram (Mermaid)

```mermaid
flowchart LR
  U["User / Tester"] -->|HTTP 80| N["Nginx (Reverse Proxy)"]
  N -->|127.0.0.1:3000| EC2["EC2: Sample App (systemd + Gunicorn)"]
  EC2 -->|app.log| CWA["CloudWatch Agent"]
  CWA -->|Logs| CWL["CloudWatch Logs"]
  CWA -->|Memory metrics (CWAgent)| CWM["CloudWatch Metrics"]
  EC2 -->|CPUUtilization (AWS/EC2)| CWM

  CWM -->|CPU > 70%| AL["CloudWatch Alarm"]
  AL --> SNS["SNS Topic (Email)"]
  AL --> EB["EventBridge Rule"]
  EB --> L["Lambda: alarm_handler"]
  L -->|Optional| SSM["SSM Run Command"]
  SSM -->|systemctl restart| EC2
```

## Why this is resume-friendly

- Shows **monitoring + alerting** fundamentals
- Demonstrates **observability** (logs + metrics + alarms)
- Uses **automation** (Lambda reacting to events)
- Uses AWS best practices: **IAM roles**, **least privilege**, **tagging**
