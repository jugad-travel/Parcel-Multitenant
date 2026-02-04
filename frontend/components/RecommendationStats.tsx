'use client'

import { useQuery } from '@tanstack/react-query'
import { api } from '@/lib/api'
import { TrendingUp, BarChart3 } from 'lucide-react'

export function RecommendationStats() {
  const { data: stats, isLoading, error } = useQuery({
    queryKey: ['recommendation-stats'],
    queryFn: () => api.getRecommendationStats(),
  })

  if (isLoading) {
    return <div className="text-center py-12">Chargement des statistiques...</div>
  }

  if (error) {
    return (
      <div className="text-center py-12 text-red-600">
        Erreur lors du chargement des statistiques
      </div>
    )
  }

  return (
    <div>
      <h2 className="text-2xl font-semibold text-gray-900 mb-6">
        Statistiques des Recommandations
      </h2>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-600">Total Recommandations</p>
              <p className="text-3xl font-bold text-gray-900 mt-2">
                {stats?.total_recommendations || 0}
              </p>
            </div>
            <TrendingUp className="h-12 w-12 text-primary-500" />
          </div>
        </div>

        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-600">Tenant ID</p>
              <p className="text-lg font-semibold text-gray-900 mt-2 break-all">
                {stats?.tenant_id || 'N/A'}
              </p>
            </div>
            <BarChart3 className="h-12 w-12 text-primary-500" />
          </div>
        </div>
      </div>
    </div>
  )
}
