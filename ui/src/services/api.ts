import axios, { AxiosInstance } from 'axios';
import type {
  AuthResponse,
  LoginCredentials,
  RegisterData,
  User,
  ChatResponse,
  DashboardStats,
  ActivityStats,
  JobApplication,
  Activity,
} from '@/types';

const API_BASE_URL = import.meta.env.VITE_API_URL || '/api';

class ApiService {
  private client: AxiosInstance;

  constructor() {
    this.client = axios.create({
      baseURL: API_BASE_URL,
      headers: {
        'Content-Type': 'application/json',
      },
    });

    // Add auth token to requests
    this.client.interceptors.request.use((config) => {
      const token = localStorage.getItem('auth_token');
      if (token) {
        config.headers.Authorization = `Bearer ${token}`;
      }
      return config;
    });

    // Handle 401 errors
    this.client.interceptors.response.use(
      (response) => response,
      (error) => {
        if (error.response?.status === 401) {
          localStorage.removeItem('auth_token');
          window.location.href = '/login';
        }
        return Promise.reject(error);
      }
    );
  }

  // Auth endpoints
  async register(data: RegisterData): Promise<AuthResponse> {
    const response = await this.client.post<AuthResponse>('/auth/register', data);
    return response.data;
  }

  async login(credentials: LoginCredentials): Promise<AuthResponse> {
    const response = await this.client.post<AuthResponse>('/auth/login', credentials);
    return response.data;
  }

  async getCurrentUser(): Promise<User> {
    const response = await this.client.get<User>('/auth/me');
    return response.data;
  }

  // Activity endpoints
  async sendMessage(message: string): Promise<ChatResponse> {
    const response = await this.client.post<ChatResponse>('/activities', { message });
    return response.data;
  }

  async getActivities(skip = 0, limit = 50): Promise<Activity[]> {
    const response = await this.client.get<Activity[]>('/activities', {
      params: { skip, limit },
    });
    return response.data;
  }

  // Application endpoints
  async getApplications(): Promise<JobApplication[]> {
    const response = await this.client.get<JobApplication[]>('/applications');
    return response.data;
  }

  async getApplication(id: number): Promise<JobApplication> {
    const response = await this.client.get<JobApplication>(`/applications/${id}`);
    return response.data;
  }

  // Dashboard endpoints
  async getDashboardStats(): Promise<DashboardStats> {
    const response = await this.client.get<DashboardStats>('/dashboard/stats');
    return response.data;
  }

  async getActivityStats(): Promise<ActivityStats[]> {
    const response = await this.client.get<ActivityStats[]>('/dashboard/activity-stats');
    return response.data;
  }
}

export const api = new ApiService();
