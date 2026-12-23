export interface UserRoleInfo {
  id: string;
  name: string;
  slug: string;
  zone_ids: string[];
}

export interface User {
  id: string;
  email: string;
  username: string;
  first_name: string;
  last_name: string;
  full_name: string;
  phone_number: string;
  department: string;
  badge_id: string;
  is_active: boolean;
  is_verified: boolean;
  is_suspended: boolean;
  is_superuser: boolean;
  roles: UserRoleInfo[];
  permissions: string[];
  allowed_zone_ids: string[] | null;
  last_login: string | null;
  created_at: string;
}

export interface TrafficZone {
  id: string;
  name: string;
  code: string;
  city: string;
  description: string;
  center_lat: number;
  center_lng: number;
  is_active: boolean;
  cameras_count: number;
}

export interface Camera {
  id: string;
  name: string;
  camera_code: string;
  zone: string;
  zone_name: string;
  road_segment: string | null;
  road_segment_name: string | null;
  location_description: string;
  latitude: number;
  longitude: number;
  ip_address: string | null;
  stream_type: "rtsp" | "upload" | "webcam";
  masked_stream_url: string;
  status: "online" | "offline" | "maintenance" | "degraded";
  is_active: boolean;
  fps: number;
  resolution: string;
  last_heartbeat: string | null;
}

export interface PaginatedResponse<T> {
  count: number;
  page: number;
  page_size: number;
  total_pages: number;
  next: string | null;
  previous: string | null;
  results: T[];
}
