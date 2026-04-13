import json
import os

import boto3


def _env_bool(name: str, default: bool = False) -> bool:
    value = os.environ.get(name)
    if value is None:
        return default
    return value.strip().lower() in ("1", "true", "yes", "y", "on")


def _extract_alarm_name(event: dict) -> str | None:
    detail = event.get("detail") or {}
    return detail.get("alarmName")


def _find_project_instances(ec2, tag_key: str, tag_value: str) -> list[str]:
    paginator = ec2.get_paginator("describe_instances")
    instance_ids: list[str] = []
    for page in paginator.paginate(
        Filters=[
            {"Name": f"tag:{tag_key}", "Values": [tag_value]},
            {"Name": "instance-state-name", "Values": ["running"]},
        ]
    ):
        for reservation in page.get("Reservations", []):
            for instance in reservation.get("Instances", []):
                instance_id = instance.get("InstanceId")
                if instance_id:
                    instance_ids.append(instance_id)
    return instance_ids


def handler(event, context):
    """
    Triggered by EventBridge on "CloudWatch Alarm State Change".
    - Always logs the alarm change event
    - Optionally restarts the EC2 service via SSM (if RESTART_ENABLED=true)
    """
    # Printing the full event is the simplest way to debug what CloudWatch/EventBridge sends.
    # You can view this in: CloudWatch -> Logs -> log group for the Lambda function.
    print("event=" + json.dumps(event))

    restart_enabled = _env_bool("RESTART_ENABLED", default=False)
    service_name = os.environ.get("SERVICE_NAME", "sample-app")
    tag_key = os.environ.get("PROJECT_TAG_KEY", "Project")
    tag_value = os.environ.get("PROJECT_TAG_VALUE", "aws-devops-monitoring")

    alarm_name = _extract_alarm_name(event)
    new_state = ((event.get("detail") or {}).get("state") or {}).get("value")

    # Safety:
    # - Only attempt restarts when the alarm state is ALARM
    # - Keep RESTART_ENABLED=false by default to avoid surprise actions
    if not restart_enabled or new_state != "ALARM":
        return {
            "ok": True,
            "restart_attempted": False,
            "alarm_name": alarm_name,
            "state": new_state,
        }

    ec2 = boto3.client("ec2")
    ssm = boto3.client("ssm")

    instance_ids = _find_project_instances(ec2, tag_key=tag_key, tag_value=tag_value)
    if not instance_ids:
        return {
            "ok": True,
            "restart_attempted": False,
            "reason": "no_running_instances_found",
            "alarm_name": alarm_name,
            "state": new_state,
        }

    # SSM Run Command executes on the instance without SSH.
    # The instance must have AmazonSSMManagedInstanceCore attached and be "managed" by SSM.
    command = f"sudo systemctl restart {service_name}"
    resp = ssm.send_command(
        InstanceIds=instance_ids,
        DocumentName="AWS-RunShellScript",
        Parameters={"commands": [command]},
        Comment=f"Restart {service_name} due to alarm {alarm_name}",
    )

    return {
        "ok": True,
        "restart_attempted": True,
        "instance_ids": instance_ids,
        "command_id": resp.get("Command", {}).get("CommandId"),
        "alarm_name": alarm_name,
        "state": new_state,
    }
