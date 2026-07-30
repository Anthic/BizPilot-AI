
import { ChatResponse, UploadResponse } from '@/types';
import apiClient from './axios';

// Notice: business_id is NOT passed in body! Backend extracts it securely from JWT Header.
export async function chatWithAgent(
  message: string,
  responseMode: 'chat' | 'structured' = 'chat'
): Promise<ChatResponse> {
  const response = await apiClient.post<ChatResponse>('/agents/chat', {
    message,
    response_mode: responseMode,
  });
  return response.data;
}

export async function uploadCSVFile(
  file: File,
  columnMap: Record<string, string> = {}
): Promise<UploadResponse> {
  const formData = new FormData();
  formData.append('file', file);
  formData.append('column_map', JSON.stringify(columnMap));

  const response = await apiClient.post<UploadResponse>('/connectors/upload', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  });
  return response.data;
}
