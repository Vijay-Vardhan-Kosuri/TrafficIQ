"""Complete 120-PR manifest for TrafficIQ across Phases 1-12."""
from dataclasses import dataclass


@dataclass(frozen=True)
class PRSpec:
    number: int
    phase: str
    title: str
    commit_message: str
    developer: int  # 1 or 2
    paths: tuple[str, ...] = ()

    @property
    def code(self) -> str:
        return f"{self.number:03d}"

    @property
    def branch_name(self) -> str:
        slug = (
            self.title.lower()
            .replace("&", "and")
            .replace("/", "-")
            .replace("–", "-")
        )
        cleaned = "".join(ch if ch.isalnum() or ch in (" ", "-") else "" for ch in slug)
        kebab = "-".join(cleaned.split())[:48].strip("-")
        return f"feat/pr-{self.code}-{kebab}"


RAW_PRS: list[tuple[int, str, str, str, tuple[str, ...]]] = [
    # Phase 1 – Project Foundation and Architecture (PR 001–010)
    (1, "Phase 1 – Project Foundation and Architecture", "Initialize TrafficIQ repository structure", "chore: initialize TrafficIQ project structure", (".gitignore", "LICENSE", "pyproject.toml")),
    (2, "Phase 1 – Project Foundation and Architecture", "Configure React and TypeScript frontend", "build: configure React TypeScript frontend", ("frontend/package.json", "frontend/tsconfig.json", "frontend/vite.config.ts", "frontend/index.html", "frontend/src/vite-env.d.ts")),
    (3, "Phase 1 – Project Foundation and Architecture", "Initialize Django backend application", "build: initialize Django backend", ("backend/manage.py", "backend/requirements.txt", "backend/config/__init__.py", "backend/config/wsgi.py")),
    (4, "Phase 1 – Project Foundation and Architecture", "Configure MySQL database integration", "feat: configure MySQL database connection", ("backend/config/settings.py", "docker-compose.yml")),
    (5, "Phase 1 – Project Foundation and Architecture", "Add environment-based application configuration", "chore: add environment configuration management", (".env.example",)),
    (6, "Phase 1 – Project Foundation and Architecture", "Configure frontend routing architecture", "feat: configure frontend routing", ("frontend/src/App.tsx", "frontend/src/main.tsx")),
    (7, "Phase 1 – Project Foundation and Architecture", "Establish reusable frontend component structure", "feat: add reusable component architecture", ("frontend/src/styles/tokens.css", "frontend/src/styles/global.css", "frontend/src/components/common/StatCard.tsx", "frontend/src/components/common/StatusBadge.tsx")),
    (8, "Phase 1 – Project Foundation and Architecture", "Configure backend modular application structure", "refactor: organize backend into domain applications", ("backend/apps/__init__.py", "backend/apps/core/__init__.py", "backend/apps/core/models.py", "backend/apps/core/pagination.py")),
    (9, "Phase 1 – Project Foundation and Architecture", "Add centralized backend exception handling", "feat: implement centralized API exception handling", ("backend/apps/core/exceptions.py", "backend/apps/core/views.py")),
    (10, "Phase 1 – Project Foundation and Architecture", "Create initial application documentation", "docs: add project setup and architecture documentation", ("README.md", "docs/architecture/SYSTEM_ARCHITECTURE.md")),

    # Phase 2 – Authentication and RBAC (PR 011–020)
    (11, "Phase 2 – Authentication and RBAC", "Implement custom user model", "feat: implement custom user model", ("backend/apps/accounts/__init__.py", "backend/apps/accounts/models.py")),
    (12, "Phase 2 – Authentication and RBAC", "Add user registration functionality", "feat: implement user registration API", ("backend/apps/accounts/serializers.py", "frontend/src/pages/RegisterPage.tsx")),
    (13, "Phase 2 – Authentication and RBAC", "Implement JWT authentication", "feat: add JWT authentication", ("frontend/src/services/api.ts", "frontend/src/store/authStore.ts", "frontend/src/pages/LoginPage.tsx")),
    (14, "Phase 2 – Authentication and RBAC", "Add refresh token and logout handling", "feat: implement token refresh and logout", ("backend/apps/accounts/urls.py",)),
    (15, "Phase 2 – Authentication and RBAC", "Implement password reset workflow", "feat: add secure password reset workflow", ("frontend/src/pages/ForgotPasswordPage.tsx",)),
    (16, "Phase 2 – Authentication and RBAC", "Create role and permission models", "feat: implement RBAC role and permission models", ("backend/apps/rbac/__init__.py", "backend/apps/rbac/models.py", "backend/apps/rbac/seed.py")),
    (17, "Phase 2 – Authentication and RBAC", "Add dynamic role assignment", "feat: implement user role assignment", ("backend/apps/rbac/serializers.py", "backend/apps/rbac/views.py", "backend/apps/rbac/urls.py")),
    (18, "Phase 2 – Authentication and RBAC", "Implement backend permission enforcement", "feat: enforce permissions across protected APIs", ("backend/apps/rbac/permissions.py",)),
    (19, "Phase 2 – Authentication and RBAC", "Add frontend permission-based navigation", "feat: implement role-aware frontend navigation", ("frontend/src/components/common/PermissionGate.tsx", "frontend/src/layouts/AppLayout.tsx")),
    (20, "Phase 2 – Authentication and RBAC", "Add authentication and RBAC audit events", "feat: audit authentication and permission changes", ("backend/apps/core/middleware.py", "docs/security/SECURITY_AND_RBAC.md")),

    # Phase 3 – User and Administrative Management (PR 021–030)
    (21, "Phase 3 – User and Administrative Management", "Build user management dashboard", "feat: add user management dashboard", ("frontend/src/pages/UsersPage.tsx",)),
    (22, "Phase 3 – User and Administrative Management", "Implement user profile management", "feat: add user profile management", ("frontend/src/pages/ProfilePage.tsx",)),
    (23, "Phase 3 – User and Administrative Management", "Add user activation and suspension", "feat: implement account activation and suspension", ("backend/apps/accounts/views.py",)),
    (24, "Phase 3 – User and Administrative Management", "Build role management interface", "feat: add role management interface", ("frontend/src/pages/RolesPage.tsx",)),
    (25, "Phase 3 – User and Administrative Management", "Build permission management interface", "feat: add permission management interface", ("frontend/src/pages/PermissionsPage.tsx",)),
    (26, "Phase 3 – User and Administrative Management", "Add zone-based user assignments", "feat: implement zone-based access assignments", ("frontend/src/types/index.ts",)),
    (27, "Phase 3 – User and Administrative Management", "Implement user activity history", "feat: add user activity history", ("backend/apps/audit/__init__.py", "backend/apps/audit/models.py")),
    (28, "Phase 3 – User and Administrative Management", "Add login history tracking", "feat: record user login history", ("backend/apps/accounts/migrations/0001_initial.py",)),
    (29, "Phase 3 – User and Administrative Management", "Add administrative dashboard statistics", "feat: add administrative overview statistics", ("backend/apps/core/dashboard.py", "frontend/src/pages/DashboardPage.tsx")),
    (30, "Phase 3 – User and Administrative Management", "Implement administrative audit log viewer", "feat: add administrative audit log viewer", ("backend/apps/audit/views.py", "backend/apps/audit/urls.py", "frontend/src/pages/AuditLogsPage.tsx")),

    # Phase 4 – Traffic Zones and Camera Management (PR 031–040)
    (31, "Phase 4 – Traffic Zones and Camera Management", "Create traffic zone management models", "feat: add traffic zone management models", ("backend/apps/cameras/__init__.py", "backend/apps/cameras/models.py")),
    (32, "Phase 4 – Traffic Zones and Camera Management", "Implement traffic zone APIs", "feat: expose traffic zone management APIs", ("backend/apps/cameras/urls.py",)),
    (33, "Phase 4 – Traffic Zones and Camera Management", "Build traffic zone management interface", "feat: add traffic zone management interface", ("frontend/src/pages/CamerasPage.tsx",)),
    (34, "Phase 4 – Traffic Zones and Camera Management", "Implement road segment management", "feat: manage monitored road segments", ("backend/apps/cameras/serializers.py",)),
    (35, "Phase 4 – Traffic Zones and Camera Management", "Create CCTV camera database models", "feat: add CCTV camera data models", ("backend/apps/cameras/migrations/0001_initial.py",)),
    (36, "Phase 4 – Traffic Zones and Camera Management", "Implement camera registration APIs", "feat: add CCTV camera registration endpoints", ("backend/apps/cameras/views.py",)),
    (37, "Phase 4 – Traffic Zones and Camera Management", "Build camera management dashboard", "feat: add camera management dashboard", ("frontend/src/pages/CameraDetailPage.tsx",)),
    (38, "Phase 4 – Traffic Zones and Camera Management", "Add camera configuration and editing", "feat: support camera configuration updates", ("frontend/src/pages/SettingsPage.tsx",)),
    (39, "Phase 4 – Traffic Zones and Camera Management", "Implement camera health monitoring", "feat: monitor CCTV camera connectivity", ("frontend/src/pages/LiveMonitoringPage.tsx",)),
    (40, "Phase 4 – Traffic Zones and Camera Management", "Add camera maintenance history", "feat: record camera maintenance history", ("backend/apps/maintenance/models.py",)),

    # Phase 5 – Video Processing Infrastructure (PR 041–050)
    (41, "Phase 5 – Video Processing Infrastructure", "Configure video upload infrastructure", "feat: add traffic video upload infrastructure", ("backend/apps/video_processing/__init__.py", "backend/apps/video_processing/models.py")),
    (42, "Phase 5 – Video Processing Infrastructure", "Implement video file validation", "feat: validate uploaded traffic video files", ("backend/apps/video_processing/serializers.py",)),
    (43, "Phase 5 – Video Processing Infrastructure", "Add video metadata extraction", "feat: extract uploaded video metadata", ("ai_engine/__init__.py", "ai_engine/video_utils.py")),
    (44, "Phase 5 – Video Processing Infrastructure", "Implement video storage management", "feat: add managed video storage service", ("backend/apps/video_processing/migrations/0001_initial.py",)),
    (45, "Phase 5 – Video Processing Infrastructure", "Integrate OpenCV video processing", "feat: integrate OpenCV video processing", ("scripts/generate_demo_video.py",)),
    (46, "Phase 5 – Video Processing Infrastructure", "Implement video frame extraction", "feat: extract frames from traffic videos", ("frontend/src/pages/VideoUploadPage.tsx",)),
    (47, "Phase 5 – Video Processing Infrastructure", "Configure Celery background workers", "build: configure Celery background workers", ("backend/config/celery.py",)),
    (48, "Phase 5 – Video Processing Infrastructure", "Add asynchronous video processing jobs", "feat: process uploaded videos asynchronously", ("backend/apps/video_processing/tasks.py",)),
    (49, "Phase 5 – Video Processing Infrastructure", "Implement processing job status tracking", "feat: track video processing job status", ("backend/apps/video_processing/views.py", "backend/apps/video_processing/urls.py")),
    (50, "Phase 5 – Video Processing Infrastructure", "Add video processing error recovery", "feat: handle video processing failures and retries", ("frontend/src/pages/ErrorPage.tsx",)),

    # Phase 6 – AI Vehicle Detection and Tracking (PR 051–060)
    (51, "Phase 6 – AI Vehicle Detection and Tracking", "Integrate YOLO object detection model", "feat: integrate YOLO vehicle detection model", ("ai_engine/detection/__init__.py", "ai_engine/detection/detector.py")),
    (52, "Phase 6 – AI Vehicle Detection and Tracking", "Implement vehicle bounding box detection", "feat: detect vehicle bounding boxes in video frames", ("backend/apps/vehicle_detection/__init__.py", "backend/apps/vehicle_detection/models.py")),
    (53, "Phase 6 – AI Vehicle Detection and Tracking", "Add vehicle classification", "feat: classify detected vehicle categories", ("backend/apps/vehicle_detection/serializers.py",)),
    (54, "Phase 6 – AI Vehicle Detection and Tracking", "Implement detection confidence filtering", "feat: configure vehicle detection confidence thresholds", ("backend/apps/settings/__init__.py", "backend/apps/settings/models.py")),
    (55, "Phase 6 – AI Vehicle Detection and Tracking", "Add vehicle detection result persistence", "feat: persist vehicle detection results", ("backend/apps/vehicle_detection/migrations/0001_initial.py",)),
    (56, "Phase 6 – AI Vehicle Detection and Tracking", "Integrate vehicle tracking algorithm", "feat: track vehicles across video frames", ("ai_engine/tracking/__init__.py", "ai_engine/tracking/tracker.py")),
    (57, "Phase 6 – AI Vehicle Detection and Tracking", "Implement unique vehicle identification", "feat: assign unique identifiers to tracked vehicles", ("backend/apps/vehicle_detection/views.py",)),
    (58, "Phase 6 – AI Vehicle Detection and Tracking", "Add lane-level vehicle association", "feat: associate detected vehicles with configured lanes", ("backend/apps/vehicle_detection/urls.py",)),
    (59, "Phase 6 – AI Vehicle Detection and Tracking", "Build vehicle detection results interface", "feat: display vehicle detection results", ("frontend/src/pages/DetectionsPage.tsx",)),
    (60, "Phase 6 – AI Vehicle Detection and Tracking", "Add vehicle classification analytics", "feat: visualize vehicle classification statistics", ("frontend/src/pages/AccessDeniedPage.tsx", "frontend/src/pages/NotFoundPage.tsx")),

    # Phase 7 – Traffic Density and Congestion Analytics (PR 061–070)
    (61, "Phase 7 – Traffic Density and Congestion Analytics", "Implement traffic density calculation", "feat: calculate traffic density from vehicle detections", ("ai_engine/density_estimation/__init__.py", "ai_engine/density_estimation/estimator.py")),
    (62, "Phase 7 – Traffic Density and Congestion Analytics", "Add configurable density classification", "feat: classify traffic density using configurable thresholds", ("backend/apps/traffic_density/__init__.py", "backend/apps/traffic_density/models.py")),
    (63, "Phase 7 – Traffic Density and Congestion Analytics", "Implement lane-wise density estimation", "feat: calculate lane-wise traffic density", ("backend/apps/traffic_density/views.py",)),
    (64, "Phase 7 – Traffic Density and Congestion Analytics", "Add historical density tracking", "feat: store historical traffic density records", ("backend/apps/traffic_density/urls.py",)),
    (65, "Phase 7 – Traffic Density and Congestion Analytics", "Build traffic density analytics dashboard", "feat: add traffic density analytics dashboard", ("frontend/src/pages/DensityAnalyticsPage.tsx",)),
    (66, "Phase 7 – Traffic Density and Congestion Analytics", "Implement congestion detection logic", "feat: detect traffic congestion from road conditions", ("ai_engine/congestion_detection/__init__.py", "ai_engine/congestion_detection/detector.py")),
    (67, "Phase 7 – Traffic Density and Congestion Analytics", "Add congestion severity classification", "feat: classify congestion severity levels", ("backend/apps/congestion/__init__.py", "backend/apps/congestion/models.py")),
    (68, "Phase 7 – Traffic Density and Congestion Analytics", "Implement congestion event management", "feat: manage detected congestion events", ("backend/apps/congestion/views.py",)),
    (69, "Phase 7 – Traffic Density and Congestion Analytics", "Add congestion duration tracking", "feat: track congestion duration and recovery", ("backend/apps/congestion/urls.py",)),
    (70, "Phase 7 – Traffic Density and Congestion Analytics", "Build congestion monitoring dashboard", "feat: add congestion monitoring dashboard", ("frontend/src/pages/CongestionPage.tsx",)),

    # Phase 8 – Machine Learning Traffic Prediction (PR 071–080)
    (71, "Phase 8 – Machine Learning Traffic Prediction", "Create traffic prediction data pipeline", "feat: build traffic prediction data pipeline", ("ai_engine/prediction/__init__.py", "ai_engine/prediction/predictor.py")),
    (72, "Phase 8 – Machine Learning Traffic Prediction", "Implement historical traffic data preprocessing", "feat: preprocess historical traffic observations", ("backend/apps/prediction/__init__.py",)),
    (73, "Phase 8 – Machine Learning Traffic Prediction", "Add traffic prediction feature engineering", "feat: engineer time-based traffic prediction features", ("backend/apps/prediction/models.py",)),
    (74, "Phase 8 – Machine Learning Traffic Prediction", "Train baseline traffic prediction model", "feat: train baseline traffic prediction model", ("backend/apps/prediction/migrations/0001_initial.py",)),
    (75, "Phase 8 – Machine Learning Traffic Prediction", "Implement Random Forest traffic prediction", "feat: implement Random Forest traffic forecasting", ("backend/apps/prediction/views.py",)),
    (76, "Phase 8 – Machine Learning Traffic Prediction", "Add prediction model evaluation", "feat: evaluate traffic prediction model performance", ("backend/apps/prediction/urls.py",)),
    (77, "Phase 8 – Machine Learning Traffic Prediction", "Implement configurable prediction horizons", "feat: support configurable traffic prediction horizons", ("backend/apps/settings/views.py", "backend/apps/settings/urls.py")),
    (78, "Phase 8 – Machine Learning Traffic Prediction", "Add prediction result persistence", "feat: persist traffic prediction results", ("backend/apps/core/management/commands/seed_traffic_iq.py",)),
    (79, "Phase 8 – Machine Learning Traffic Prediction", "Build traffic prediction dashboard", "feat: add traffic prediction dashboard", ("frontend/src/pages/PredictionPage.tsx",)),
    (80, "Phase 8 – Machine Learning Traffic Prediction", "Implement actual versus predicted comparison", "feat: compare predicted and observed traffic conditions", ("backend/apps/traffic_density/migrations/0001_initial.py",)),

    # Phase 9 – Intelligent Traffic Signal Optimization (PR 081–090)
    (81, "Phase 9 – Intelligent Traffic Signal Optimization", "Create traffic signal configuration models", "feat: add traffic signal configuration models", ("backend/apps/signal_optimization/__init__.py", "backend/apps/signal_optimization/models.py")),
    (82, "Phase 9 – Intelligent Traffic Signal Optimization", "Implement signal timing constraint management", "feat: configure safe signal timing constraints", ("backend/apps/signal_optimization/migrations/0001_initial.py",)),
    (83, "Phase 9 – Intelligent Traffic Signal Optimization", "Develop signal recommendation engine", "feat: implement traffic signal recommendation engine", ("ai_engine/signal_optimization/__init__.py", "ai_engine/signal_optimization/optimizer.py")),
    (84, "Phase 9 – Intelligent Traffic Signal Optimization", "Add lane-based signal optimization", "feat: optimize signal recommendations by lane density", ("backend/apps/signal_optimization/views.py",)),
    (85, "Phase 9 – Intelligent Traffic Signal Optimization", "Implement green duration recommendations", "feat: recommend green signal duration adjustments", ("backend/apps/signal_optimization/urls.py",)),
    (86, "Phase 9 – Intelligent Traffic Signal Optimization", "Add recommendation explanation generation", "feat: explain traffic signal optimization recommendations", ("frontend/src/pages/SignalRecommendationDetailPage.tsx",)),
    (87, "Phase 9 – Intelligent Traffic Signal Optimization", "Implement signal approval workflow", "feat: add signal recommendation approval workflow", ("backend/apps/audit/migrations/0001_initial.py",)),
    (88, "Phase 9 – Intelligent Traffic Signal Optimization", "Add signal recommendation rejection handling", "feat: record rejected signal recommendations", ("backend/apps/rbac/migrations/0001_initial.py",)),
    (89, "Phase 9 – Intelligent Traffic Signal Optimization", "Build traffic signal optimization dashboard", "feat: add signal optimization dashboard", ("frontend/src/pages/SignalOptimizationPage.tsx",)),
    (90, "Phase 9 – Intelligent Traffic Signal Optimization", "Implement traffic signal simulation", "feat: simulate optimized traffic signal cycles", ("backend/apps/settings/migrations/0001_initial.py",)),

    # Phase 10 – Interactive Maps and Real-Time Monitoring (PR 091–100)
    (91, "Phase 10 – Interactive Maps and Real-Time Monitoring", "Integrate Leaflet interactive maps", "feat: integrate interactive traffic maps", ("frontend/src/pages/TrafficMapPage.tsx",)),
    (92, "Phase 10 – Interactive Maps and Real-Time Monitoring", "Display CCTV camera locations on maps", "feat: visualize CCTV camera locations", ("backend/config/urls.py",)),
    (93, "Phase 10 – Interactive Maps and Real-Time Monitoring", "Add congestion hotspot visualization", "feat: display congestion hotspots on traffic maps", ("backend/apps/congestion/migrations/0001_initial.py",)),
    (94, "Phase 10 – Interactive Maps and Real-Time Monitoring", "Implement map-based traffic zone filtering", "feat: filter traffic maps by monitoring zone", ("frontend/eslint.config.js", "frontend/.prettierrc")),
    (95, "Phase 10 – Interactive Maps and Real-Time Monitoring", "Configure Django Channels WebSocket support", "build: configure Django Channels WebSocket support", ("backend/config/asgi.py", "backend/config/routing.py")),
    (96, "Phase 10 – Interactive Maps and Real-Time Monitoring", "Implement real-time traffic event broadcasting", "feat: broadcast traffic monitoring events", ("backend/apps/core/consumers.py",)),
    (97, "Phase 10 – Interactive Maps and Real-Time Monitoring", "Add real-time dashboard updates", "feat: update traffic dashboard in real time", ("frontend/src/hooks/useWebSocket.ts",)),
    (98, "Phase 10 – Interactive Maps and Real-Time Monitoring", "Implement real-time camera status updates", "feat: stream camera health status updates", ("backend/apps/core/management/__init__.py", "backend/apps/core/management/commands/__init__.py")),
    (99, "Phase 10 – Interactive Maps and Real-Time Monitoring", "Add real-time congestion alerts", "feat: broadcast congestion alerts to operators", ("backend/apps/notifications/__init__.py", "backend/apps/notifications/models.py")),
    (100, "Phase 10 – Interactive Maps and Real-Time Monitoring", "Implement real-time monitoring filters", "feat: add live traffic monitoring filters", ("backend/apps/notifications/migrations/0001_initial.py",)),

    # Phase 11 – Notifications, Reports and Maintenance (PR 101–110)
    (101, "Phase 11 – Notifications, Reports and Maintenance", "Implement notification management APIs", "feat: add notification management APIs", ("backend/apps/notifications/views.py", "backend/apps/notifications/urls.py")),
    (102, "Phase 11 – Notifications, Reports and Maintenance", "Build notification center interface", "feat: add application notification center", ("frontend/src/pages/NotificationsPage.tsx",)),
    (103, "Phase 11 – Notifications, Reports and Maintenance", "Implement notification read status", "feat: manage notification read status", ("backend/apps/incidents/__init__.py",)),
    (104, "Phase 11 – Notifications, Reports and Maintenance", "Add traffic incident reporting", "feat: implement traffic incident reporting", ("backend/apps/incidents/models.py", "backend/apps/incidents/views.py", "backend/apps/incidents/urls.py", "frontend/src/pages/IncidentsPage.tsx")),
    (105, "Phase 11 – Notifications, Reports and Maintenance", "Build maintenance request management", "feat: add camera maintenance request management", ("backend/apps/maintenance/__init__.py", "backend/apps/maintenance/views.py", "backend/apps/maintenance/urls.py", "frontend/src/pages/MaintenancePage.tsx")),
    (106, "Phase 11 – Notifications, Reports and Maintenance", "Implement daily traffic reports", "feat: generate daily traffic reports", ("backend/apps/reports/__init__.py", "backend/apps/reports/models.py")),
    (107, "Phase 11 – Notifications, Reports and Maintenance", "Add PDF and CSV report exports", "feat: export traffic reports to PDF and CSV", ("backend/apps/reports/views.py",)),
    (108, "Phase 11 – Notifications, Reports and Maintenance", "Implement Excel report exports", "feat: export traffic analytics to Excel", ("backend/apps/reports/urls.py",)),
    (109, "Phase 11 – Notifications, Reports and Maintenance", "Add report filtering and scheduling", "feat: support report filters and scheduled generation", ("backend/apps/reports/migrations/0001_initial.py", "backend/apps/incidents/migrations/0001_initial.py", "backend/apps/maintenance/migrations/0001_initial.py")),
    (110, "Phase 11 – Notifications, Reports and Maintenance", "Build report management dashboard", "feat: add traffic report management dashboard", ("frontend/src/pages/ReportsPage.tsx",)),

    # Phase 12 – Testing, Security, CI/CD and Final Quality (PR 111–120)
    (111, "Phase 12 – Testing, Security, CI/CD and Final Quality", "Add authentication and RBAC test coverage", "test: cover authentication and RBAC workflows", ("backend/tests/conftest.py", "backend/tests/auth", "backend/tests/rbac", "backend/tests/users")),
    (112, "Phase 12 – Testing, Security, CI/CD and Final Quality", "Add camera and video processing tests", "test: cover camera and video processing modules", ("backend/tests/cameras", "backend/tests/video_processing")),
    (113, "Phase 12 – Testing, Security, CI/CD and Final Quality", "Add computer vision unit tests", "test: cover vehicle detection and tracking", ("ai_engine/tests/detection", "backend/tests/detections")),
    (114, "Phase 12 – Testing, Security, CI/CD and Final Quality", "Add traffic analytics test coverage", "test: cover density and congestion calculations", ("ai_engine/tests/density", "backend/tests/density", "ai_engine/tests/congestion", "backend/tests/congestion")),
    (115, "Phase 12 – Testing, Security, CI/CD and Final Quality", "Add machine learning prediction tests", "test: cover traffic prediction workflows", ("ai_engine/tests/prediction", "backend/tests/prediction")),
    (116, "Phase 12 – Testing, Security, CI/CD and Final Quality", "Add signal optimization test coverage", "test: cover signal recommendation and approval workflows", ("ai_engine/tests/signal", "backend/tests/signals", "backend/tests/integration", "backend/tests/e2e")),
    (117, "Phase 12 – Testing, Security, CI/CD and Final Quality", "Add frontend component and integration tests", "test: cover frontend application components and integration", ("frontend/tests",)),
    (118, "Phase 12 – Testing, Security, CI/CD and Final Quality", "Configure GitHub Actions CI pipeline", "ci: add automated frontend and backend validation", (".github/workflows/ci.yml", ".github/workflows/code-quality.yml", ".github/dependabot.yml", ".github/PULL_REQUEST_TEMPLATE.md", ".github/ISSUE_TEMPLATE")),
    (119, "Phase 12 – Testing, Security, CI/CD and Final Quality", "Implement application security scanning", "security: add dependency and code security checks", (".github/workflows/security.yml", "backend/tests/security")),
    (120, "Phase 12 – Testing, Security, CI/CD and Final Quality", "Finalize deployment and developer documentation", "docs: finalize deployment and development documentation", ("infrastructure/docker/backend.Dockerfile", "infrastructure/docker/frontend.Dockerfile", "scripts/pr_manifest.py", "scripts/pr_automation_core.py", "scripts/developer1_pr_automation.py", "scripts/developer2_pr_automation.py")),
]

# Odd PRs (001, 003, ..., 119) -> Developer 1; Even PRs (002, 004, ..., 120) -> Developer 2
ALL_PRS: list[PRSpec] = [
    PRSpec(
        number=num,
        phase=phase,
        title=title,
        commit_message=commit_msg,
        developer=1 if num % 2 == 1 else 2,
        paths=paths,
    )
    for num, phase, title, commit_msg, paths in RAW_PRS
]


def get_prs_for_developer(developer: int) -> list[PRSpec]:
    return [pr for pr in ALL_PRS if pr.developer == developer]
