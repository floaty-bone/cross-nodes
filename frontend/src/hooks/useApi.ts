// src/hooks/useApi.ts
import { useState, useCallback } from 'react';
import { apiClient } from '@/lib/api';

interface UseApiOptions<T> {
  onSuccess?: (data: T) => void;
  onError?: (error: Error) => void;
}

export function useApi<T = any>(requireAuth: boolean = true) {
  const [data, setData] = useState<T | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const execute = useCallback(
    async (
      endpoint: string,
      options: RequestInit = {},
      callbacks?: UseApiOptions<T>
    ) => {
      try {
        setLoading(true);
        setError(null);
        
        const result = await apiClient.request<T>(endpoint, options, requireAuth);
        setData(result);
        
        if (callbacks?.onSuccess) {
          callbacks.onSuccess(result);
        }
        
        return result;
      } catch (err) {
        const errorMessage = err instanceof Error ? err.message : 'An error occurred';
        setError(errorMessage);
        
        if (callbacks?.onError) {
          callbacks.onError(err instanceof Error ? err : new Error(errorMessage));
        }
        
        throw err;
      } finally {
        setLoading(false);
      }
    },
    [requireAuth]
  );

  const reset = useCallback(() => {
    setData(null);
    setError(null);
    setLoading(false);
  }, []);

  return {
    data,
    loading,
    error,
    execute,
    reset,
  };
}