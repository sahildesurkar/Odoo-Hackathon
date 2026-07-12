"""
notifications/db_helpers.py

Helpers for inserting and reading activity logs and notifications.
Every action in the system (allocation, booking, maintenance approval etc.)
calls log_activity() to write a record to the activity_logs collection.
"""

from datetime import datetime
from bson import ObjectId
from core.db import db

# Collections
activity_logs_collection = db["activity_logs"]
notifications_collection  = db["notifications"]


def log_activity(action, performed_by_id, performed_by_name, details="", entity_type="", entity_id=None):
    """
    Records an action into the activity log.
    This powers the 'Recent Activity' feed on the Dashboard
    and the full Activity Logs page.

    action          : Short description e.g. "Asset Allocated"
    performed_by_id : MongoDB user _id string of the actor
    performed_by_name: Display name of the actor
    details         : Longer human-readable description
    entity_type     : "asset" | "booking" | "maintenance" | "transfer" | "audit"
    entity_id       : Optional reference ID of the related entity
    """
    doc = {
        "action":             action,
        "performed_by_id":    performed_by_id,
        "performed_by_name":  performed_by_name,
        "details":            details,
        "entity_type":        entity_type,
        "entity_id":          entity_id,
        "created_at":         datetime.utcnow(),
    }
    activity_logs_collection.insert_one(doc)


def get_recent_activity(limit=10):
    """
    Returns the most recent activity log entries for the dashboard feed.
    Sorted newest-first.
    """
    logs = activity_logs_collection.find(
        {}, {"_id": 1, "action": 1, "performed_by_name": 1, "details": 1, "created_at": 1}
    ).sort("created_at", -1).limit(limit)

    result = []
    for log in logs:
        result.append({
            "id":      str(log["_id"]),
            "action":  log.get("action", ""),
            "by":      log.get("performed_by_name", ""),
            "details": log.get("details", ""),
            "time":    log["created_at"].isoformat() if log.get("created_at") else "",
        })
    return result


def create_notification(user_id, title, message, notif_type="info"):
    """
    Creates a notification for a specific user.
    notif_type: "info" | "warning" | "success" | "danger"
    """
    doc = {
        "user_id":    user_id,
        "title":      title,
        "message":    message,
        "type":       notif_type,
        "is_read":    False,
        "created_at": datetime.utcnow(),
    }
    notifications_collection.insert_one(doc)


def get_unread_count(user_id):
    """
    Returns the count of unread notifications for a user.
    Used for the notification badge in the header.
    """
    return notifications_collection.count_documents(
        {"user_id": user_id, "is_read": False}
    )
