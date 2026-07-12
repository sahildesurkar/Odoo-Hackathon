"""
dashboard/views.py

Returns all KPI metrics and recent activity for the Dashboard screen.

GET /api/dashboard/kpis/
    - Assets Available / Allocated / Under Maintenance
    - Active Bookings
    - Pending Transfers
    - Upcoming Returns
    - Overdue Returns
    - Recent Activity feed (last 10 actions)
"""

from datetime import datetime
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated

from core.db import db
from notifications.db_helpers import get_recent_activity


# MongoDB collections used for KPI counts
assets_collection      = db["assets"]
allocations_collection = db["allocations"]
bookings_collection    = db["bookings"]
maintenance_collection = db["maintenance_requests"]


class DashboardKPIView(APIView):
    """
    Aggregates all KPI numbers the dashboard needs.
    Any authenticated user can call this endpoint.
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        now = datetime.utcnow()

        # ── Asset Counts ────────────────────────────────────────────────
        assets_available    = assets_collection.count_documents({"status": "Available"})
        assets_allocated    = assets_collection.count_documents({"status": "Allocated"})
        assets_maintenance  = assets_collection.count_documents({"status": "Under Maintenance"})
        total_assets        = assets_collection.count_documents({})

        # ── Bookings ─────────────────────────────────────────────────────
        active_bookings = bookings_collection.count_documents({"status": "Ongoing"})

        # ── Transfers ────────────────────────────────────────────────────
        pending_transfers = allocations_collection.count_documents(
            {"transfer_status": "Requested"}
        )

        # ── Returns ──────────────────────────────────────────────────────
        # Overdue: allocations whose expected_return_date is in the past and not yet returned
        overdue_returns = allocations_collection.count_documents({
            "return_date":     None,                 # Not yet returned
            "expected_return": {"$lt": now},         # Past due date
        })

        # Upcoming: return date is in the future (next 7 days)
        from datetime import timedelta
        upcoming_cutoff = now + timedelta(days=7)
        upcoming_returns = allocations_collection.count_documents({
            "return_date":     None,
            "expected_return": {"$gte": now, "$lte": upcoming_cutoff},
        })

        # ── Maintenance Today ─────────────────────────────────────────────
        today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        today_end   = now.replace(hour=23, minute=59, second=59)
        maintenance_today = maintenance_collection.count_documents({
            "status": {"$in": ["Approved", "In Progress"]},
            "updated_at": {"$gte": today_start, "$lte": today_end},
        })

        # ── Recent Activity Feed ──────────────────────────────────────────
        recent_activity = get_recent_activity(limit=10)

        return Response({
            "kpis": {
                "assets_available":   assets_available,
                "assets_allocated":   assets_allocated,
                "assets_maintenance": assets_maintenance,
                "total_assets":       total_assets,
                "active_bookings":    active_bookings,
                "pending_transfers":  pending_transfers,
                "overdue_returns":    overdue_returns,
                "upcoming_returns":   upcoming_returns,
                "maintenance_today":  maintenance_today,
            },
            "recent_activity": recent_activity,
        }, status=status.HTTP_200_OK)
