'use client'

import { useEffect, useState } from 'react'
import { useTenant } from '@/hooks/useTenant'
import { ProductList } from '@/components/ProductList'
import { RecommendationStats } from '@/components/RecommendationStats'
import { Header } from '@/components/Header'

export default function Dashboard() {
  const { tenant, loading } = useTenant()
  const [activeTab, setActiveTab] = useState<'products' | 'recommendations'>('products')

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-lg">Chargement...</div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <Header tenant={tenant} />
      
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900">
            Dashboard Parcel
          </h1>
          <p className="mt-2 text-gray-600">
            Gestion des produits et recommandations pour {tenant?.name || 'votre organisation'}
          </p>
        </div>

        {/* Tabs */}
        <div className="border-b border-gray-200 mb-6">
          <nav className="-mb-px flex space-x-8">
            <button
              onClick={() => setActiveTab('products')}
              className={`py-4 px-1 border-b-2 font-medium text-sm ${
                activeTab === 'products'
                  ? 'border-primary-500 text-primary-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
              }`}
            >
              Produits
            </button>
            <button
              onClick={() => setActiveTab('recommendations')}
              className={`py-4 px-1 border-b-2 font-medium text-sm ${
                activeTab === 'recommendations'
                  ? 'border-primary-500 text-primary-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
              }`}
            >
              Recommandations
            </button>
          </nav>
        </div>

        {/* Content */}
        {activeTab === 'products' && <ProductList />}
        {activeTab === 'recommendations' && <RecommendationStats />}
      </main>
    </div>
  )
}
