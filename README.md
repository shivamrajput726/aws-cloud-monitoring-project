# 🚀 AWS DevOps Monitoring System (EC2 + Nginx + CloudWatch + SNS + Lambda)

![AWS](https://img.shields.io/badge/AWS-EC2%20%7C%20CloudWatch%20%7C%20SNS%20%7C%20Lambda-orange)
![Python](https://img.shields.io/badge/Python-3.12-blue)
![Flask](https://img.shields.io/badge/Flask-Web%20API-black)
![Nginx](https://img.shields.io/badge/Nginx-Reverse%20Proxy-green)
![Linux](https://img.shields.io/badge/Amazon%20Linux-2023-yellowgreen)
![Status](https://img.shields.io/badge/Status-Resume--Ready-brightgreen)

A **resume-level, beginner-friendly DevOps monitoring project** that deploys a Flask app on **AWS EC2**, serves it through **Nginx**, and implements **observability + alerting + automation** using **CloudWatch**, **SNS**, and **Lambda**.

---

## ✨ What this project demonstrates

- ✅ EC2 hosting (Amazon Linux 2023)
- ✅ Reverse proxy with Nginx (**80 -> 3000**)
- ✅ systemd service management (auto-start + restart)
- ✅ Centralized logs (CloudWatch Logs)
- ✅ Metrics (CPU + memory) with CloudWatch / CloudWatch Agent
- ✅ Alerting: CloudWatch Alarm when **CPU > 70%**
- ✅ Notifications: SNS email
- ✅ Automation: EventBridge -> Lambda (log the alert; optional restart via SSM)

---

## 🏗️ Architecture (text diagram)

```text
User
  |
  | HTTP :80
  v
Nginx (Reverse Proxy)
  |
  | http://127.0.0.1:3000
  v
Gunicorn + Flask (systemd service) -----------+
  |                                           |
  | writes app log                            | publishes CPU (AWS/EC2)
  v                                           v
/var/log/sample-app/app.log              CloudWatch Metrics
  |                                           |
  | CloudWatch Agent ships logs + memory       | Alarm: CPU > 70%
  v                                           v
CloudWatch Logs                           CloudWatch Alarm
                                              |            \
                                              |             \
                                              v              v
                                          SNS Email      EventBridge Rule
                                                           |
                                                           v
                                                     Lambda (alarm handler)
                                                           |
                                                           v
                                           (optional) SSM Run Command -> systemctl restart
```

---

## 🧰 Tech stack

- **AWS**: EC2, CloudWatch (Metrics/Logs/Alarms), SNS, Lambda, EventBridge, SSM (optional)
- **OS**: Amazon Linux 2023
- **App**: Python + Flask + Gunicorn
- **Proxy**: Nginx
- **Service manager**: systemd
- **Automation**: AWS CLI scripts (PowerShell) + JSON policy templates

---

## 📁 Repository structure

```text
.
|-- app/                    # Flask app package + WSGI entrypoint + requirements
|-- cloudwatch-agent/       # CloudWatch Agent config + install script
|-- docs/                   # Setup + architecture + resume bullets + production notes
|-- ec2/                    # systemd + nginx templates
|-- infra/                  # IAM policies + EventBridge patterns
|-- lambda/                 # Lambda function (alarm handler)
`-- scripts/
    |-- aws/                # PowerShell helpers for AWS CLI
    `-- ec2/                # EC2 bootstrap script
```

---

## 🧪 Run locally (quick start)

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r app/requirements.txt
python app/app.py
```

Test:
```bash
curl http://localhost:3000/health
```

---

## ☁️ Deploy on AWS (beginner-friendly)

Follow the full step-by-step guide:
- `docs/SETUP.md`

It covers:
- EC2 launch + IAM role + Security Group
- Deploying the app (systemd + Gunicorn)
- Nginx reverse proxy (port 80)
- CloudWatch Agent (logs + memory metrics)
- CloudWatch Alarm (CPU > 70%) + SNS email
- EventBridge + Lambda automation (optional SSM restart)
- Cleanup steps (avoid charges)

---

## 🧾 Commands used (high level)

### systemd
```bash
sudo systemctl daemon-reload
sudo systemctl enable --now sample-app
sudo systemctl restart sample-app
sudo systemctl status sample-app --no-pager
journalctl -u sample-app -n 100 --no-pager
```

### Nginx
```bash
sudo dnf -y install nginx
sudo cp -f ec2/nginx/sample-app.conf /etc/nginx/conf.d/sample-app.conf
sudo nginx -t
sudo systemctl enable --now nginx
sudo systemctl reload nginx
```

### Flask / Gunicorn
```bash
python app/app.py                 # local dev
gunicorn --bind 127.0.0.1:3000 wsgi:app   # production pattern (systemd uses this)
```

---

## 📸 Screenshots

### App Running
![Flask App Running](docs/screenshots/flask-app-running.png)

### EC2 Instance
![EC2 Status](docs/screenshots/ec2-status.png)

### Service Running
![Flask Service Running](docs/screenshots/flask-service-running.png)

---

## 🔮 Future improvements (production-ready ideas)

See `docs/PRODUCTION.md` for detailed suggestions. Highlights:

- 🔒 HTTPS with ACM + ALB, remove public SSH (use SSM Session Manager)
- 📦 Infrastructure as Code (Terraform/CloudFormation)
- 📈 CloudWatch Dashboards + structured JSON logs
- 🧪 Tracing with OpenTelemetry / X-Ray
- 🔁 CI/CD with GitHub Actions + CodeDeploy/SSM

---

## 🧠 Resume bullets

Ready-to-paste bullets:
- `docs/RESUME.md`
