'use client'

import { useQuery } from '@tanstack/react-query'
import { api } from '@/lib/api'
import { ProductCard } from './ProductCard'
import { Plus } from 'lucide-react'

export function ProductList() {
  const { data: products, isLoading, error } = useQuery({
    queryKey: ['products'],
    queryFn: () => api.getProducts({ limit: 50 }),
  })

  if (isLoading) {
    return <div className="text-center py-12">Chargement des produits...</div>
  }

  if (error) {
    return (
      <div className="text-center py-12 text-red-600">
        Erreur lors du chargement des produits
      </div>
    )
  }

  return (
    <div>
      <div className="flex justify-between items-center mb-6">
        <h2 className="text-2xl font-semibold text-gray-900">
          Produits ({products?.length || 0})
        </h2>
        <button className="flex items-center space-x-2 px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700">
          <Plus className="h-5 w-5" />
          <span>Ajouter un produit</span>
        </button>
      </div>

      {products && products.length > 0 ? (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {products.map((product) => (
            <ProductCard key={product.id} product={product} />
          ))}
        </div>
      ) : (
        <div className="text-center py-12 bg-white rounded-lg border border-gray-200">
          <p className="text-gray-500">Aucun produit pour le moment</p>
        </div>
      )}
    </div>
  )
}
