export enum ActivityType {
  FOUND_POSITION = "found_position",
  SENT_CV = "sent_cv",
  CV_FORWARDED = "cv_forwarded",
  SCREENING_INTERVIEW = "screening_interview",
  TECHNICAL_INTERVIEW = "technical_interview",
  DIRECTOR_VP_INTERVIEW = "director_vp_interview",
  HR_INTERVIEW = "hr_interview",
  REFERENCES_CHECK = "references_check",
  OFFER = "offer",
  REJECTION = "rejection",
  OTHER = "other",
}

export interface User {
  id: number;
  username: string;
  email: string;
  created_at: string;
}

export interface Activity {
  id: number;
  activity_type: ActivityType;
  description: string | null;
  contact_person: string | null;
  activity_date: string;
  created_at: string;
  application_id: number;
}

export interface JobApplication {
  id: number;
  company: string;
  position: string;
  created_at: string;
  updated_at: string;
  activities: Activity[];
}

export interface ApplicationSummary {
  id: number;
  company: string;
  position: string;
  latest_activity: ActivityType;
  latest_activity_date: string;
  total_activities: number;
  created_at: string;
}

export interface DashboardStats {
  total_applications: number;
  active_applications: number;
  offers: number;
  rejections: number;
  pending_interviews: number;
  applications: ApplicationSummary[];
}

export interface ActivityStats {
  activity_type: ActivityType;
  count: number;
}

export interface ChatResponse {
  success: boolean;
  message: string;
  activity?: Activity;
  application?: JobApplication;
}

export interface LoginCredentials {
  username: string;
  password: string;
}

export interface RegisterData {
  username: string;
  email: string;
  password: string;
}

export interface AuthResponse {
  access_token: string;
  token_type: string;
  user: User;
}
