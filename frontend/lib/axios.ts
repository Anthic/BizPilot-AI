import axios from 'axios';
import { createClient } from './supabase';

const apiClient = axios.create({
  baseURL: process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000',
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 30000,
});

// Request interceptor — inject Supabase JWT on every request
apiClient.interceptors.request.use(
  async (config) => {
    
    const supabase = createClient();
    const {
      data: { session },
    } = await supabase.auth.getSession();

    if (!session?.access_token) {
      return Promise.reject(new Error('No active session — user not authenticated.'));
    }

    config.headers.Authorization = `Bearer ${session.access_token}`;
    return config;
  },
  (error) => Promise.reject(error)
);

// Response interceptor — global 401 handler
apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    if (
      error.response?.status === 401 &&
      typeof window !== 'undefined' &&
      window.location.pathname !== '/login'
    ) {
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

export default apiClient;
