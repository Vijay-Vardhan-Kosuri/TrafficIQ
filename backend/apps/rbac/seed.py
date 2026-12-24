"""Seed definitions for TrafficIQ RBAC roles and granular permissions."""

from apps.rbac.models import Permission, Role, RolePermission

PERMISSIONS_CATALOG = [
    # Dashboard & Monitoring
    ("dashboard.view", "View Traffic Dashboard", "dashboard"),
    # Users & RBAC
    ("users.view", "View Users", "users"),
    ("users.manage", "Create, Update & Suspend Users", "users"),
    ("roles.view", "View Roles & Permissions", "rbac"),
    ("roles.manage", "Manage Roles & Permissions", "rbac"),
    # Cameras & Zones
    ("cameras.view", "View Cameras & Zones", "cameras"),
    ("cameras.manage", "Create, Update & Deactivate Cameras", "cameras"),
    ("zones.manage", "Manage Traffic Zones & Road Segments", "cameras"),
    # Video & Detection
    ("videos.upload", "Upload Traffic Videos", "video_processing"),
    ("videos.process", "Trigger & Monitor Video Processing", "video_processing"),
    ("detections.view", "View Vehicle Detection Results", "vehicle_detection"),
    # Density, Congestion & Predictions
    ("density.view", "View Traffic Density Analytics", "traffic_density"),
    ("density.configure", "Configure Density Thresholds", "traffic_density"),
    ("congestion.view", "View Congestion Events", "congestion"),
    ("predictions.view", "View Traffic Predictions", "prediction"),
    ("predictions.run", "Generate & Train Traffic Predictions", "prediction"),
    # Signal Optimization
    ("signals.view", "View Signal Configurations & Recommendations", "signal_optimization"),
    ("signals.recommend", "Generate & Simulate Signal Recommendations", "signal_optimization"),
    ("signals.approve", "Approve or Reject Signal Recommendations", "signal_optimization"),
    # Incidents
    ("incidents.view", "View Traffic Incidents", "incidents"),
    ("incidents.manage", "Report & Update Traffic Incidents", "incidents"),
    # Notifications
    ("notifications.view", "View Notifications", "notifications"),
    # Maintenance
    ("maintenance.view", "View Maintenance Requests & Camera Health", "maintenance"),
    ("maintenance.manage", "Manage Maintenance Requests", "maintenance"),
    # Reports
    ("reports.view", "View Traffic Reports", "reports"),
    ("reports.export", "Generate & Export Traffic Reports", "reports"),
    # Audit & Settings
    ("audit.view", "View System Audit Logs", "audit"),
    ("settings.view", "View System Settings", "settings"),
    ("settings.manage", "Modify System Settings", "settings"),
]

ROLE_DEFINITIONS = {
    "city_auditor": {
        "name": "City Authority / Read-Only Auditor",
        "description": "View authorized traffic dashboards, approved reports, signal history, and permitted audit logs.",
        "parent": None,
        "permissions": [
            "dashboard.view",
            "cameras.view",
            "density.view",
            "congestion.view",
            "predictions.view",
            "signals.view",
            "incidents.view",
            "notifications.view",
            "reports.view",
            "audit.view",
        ],
    },
    "maintenance_engineer": {
        "name": "Maintenance Engineer",
        "description": "Monitor camera and sensor health, manage maintenance requests, and record equipment failures.",
        "parent": None,
        "permissions": [
            "dashboard.view",
            "cameras.view",
            "notifications.view",
            "maintenance.view",
            "maintenance.manage",
        ],
    },
    "traffic_analyst": {
        "name": "Traffic Analyst",
        "description": "Analyze historical traffic data, prediction accuracy, density trends, and export reports.",
        "parent": "city_auditor",
        "permissions": [
            "detections.view",
            "predictions.run",
            "reports.export",
        ],
    },
    "traffic_operator": {
        "name": "Traffic Operator",
        "description": "Monitor live feeds, vehicle detections, density, report incidents, and submit/simulate signal adjustments.",
        "parent": "city_auditor",
        "permissions": [
            "videos.upload",
            "videos.process",
            "detections.view",
            "incidents.manage",
            "signals.recommend",
            "maintenance.view",
        ],
    },
    "traffic_admin": {
        "name": "Traffic Control Administrator",
        "description": "Manage assigned traffic zones, cameras, operators, and approve traffic signal recommendations.",
        "parent": "traffic_operator",
        "permissions": [
            "users.view",
            "cameras.manage",
            "zones.manage",
            "density.configure",
            "predictions.run",
            "signals.approve",
            "reports.export",
            "maintenance.manage",
            "settings.view",
        ],
    },
    "super_admin": {
        "name": "Super Admin",
        "description": "Highest level of authority with complete system, user, RBAC, infrastructure, and settings control.",
        "parent": "traffic_admin",
        "permissions": [code for code, _, _ in PERMISSIONS_CATALOG],
    },
}


def ensure_rbac_seeded():
    """Idempotently create all standard TrafficIQ permissions and roles."""
    perm_map = {}
    for code, name, module in PERMISSIONS_CATALOG:
        perm, _ = Permission.objects.get_or_create(
            code=code,
            defaults={"name": name, "module": module, "description": name},
        )
        perm_map[code] = perm

    role_map = {}
    # Create roles first without parents so parent links resolve cleanly
    for slug, cfg in ROLE_DEFINITIONS.items():
        role, _ = Role.objects.get_or_create(
            slug=slug,
            defaults={
                "name": cfg["name"],
                "description": cfg["description"],
                "is_system_role": True,
            },
        )
        role_map[slug] = role

    for slug, cfg in ROLE_DEFINITIONS.items():
        role = role_map[slug]
        parent_slug = cfg.get("parent")
        if parent_slug and role.parent_role != role_map[parent_slug]:
            role.parent_role = role_map[parent_slug]
            role.save(update_fields=["parent_role", "updated_at"])

        for p_code in cfg["permissions"]:
            RolePermission.objects.get_or_create(role=role, permission=perm_map[p_code])

    return role_map, perm_map
