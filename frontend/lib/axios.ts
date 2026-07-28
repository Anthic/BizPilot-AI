import axios from "axios";
import { createClient } from "./supabase";

const supabase = createClient()

const apiClient = axios.create({
    baseURL : process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000',
    headers : {
        'Content-Type' : 'application/json'
    },
    timeout : 15000
})

// requested interceptor : inject supabase jwt automatically

apiClient.interceptors.request.use(async (config) => {
  const { data: { session } } = await supabase.auth.getSession();

  if (!session?.access_token) {
    return Promise.reject(new Error('No active session — user not authenticated.'));
  }

  config.headers.Authorization = `Bearer ${session.access_token}`;
  return config;
}, (error) => Promise.reject(error));


//response interceptor : global errorr handling

apiClient.interceptors.response.use((response) => response,
(error) =>{
    if (
      error.response?.status === 401 &&
      typeof window !== 'undefined' &&
      window.location.pathname !== '/login'
    ) {
      window.location.href = '/login';
    }
    return Promise.reject(error)
})

export default apiClient;