import { useQuery } from '@tanstack/react-query'
import { api } from '@/lib/api'

export function useTenant() {
  const { data: tenant, isLoading: loading, error } = useQuery({
    queryKey: ['tenant'],
    queryFn: () => api.getTenant(),
    retry: 1,
  })

  return {
    tenant,
    loading,
    error,
  }
}
