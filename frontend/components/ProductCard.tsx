'use client'

import { Product } from '@/lib/api'
import { ShoppingBag, Euro } from 'lucide-react'

interface ProductCardProps {
  product: Product
}

export function ProductCard({ product }: ProductCardProps) {
  return (
    <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6 hover:shadow-md transition-shadow">
      {product.images && product.images.length > 0 ? (
        <img
          src={product.images[0]}
          alt={product.title}
          className="w-full h-48 object-cover rounded-lg mb-4"
        />
      ) : (
        <div className="w-full h-48 bg-gray-100 rounded-lg mb-4 flex items-center justify-center">
          <ShoppingBag className="h-12 w-12 text-gray-400" />
        </div>
      )}

      <h3 className="text-lg font-semibold text-gray-900 mb-2 line-clamp-2">
        {product.title}
      </h3>

      {product.description && (
        <p className="text-sm text-gray-600 mb-4 line-clamp-2">
          {product.description}
        </p>
      )}

      <div className="flex justify-between items-center">
        {product.price && (
          <div className="flex items-center space-x-1 text-lg font-bold text-primary-600">
            <Euro className="h-5 w-5" />
            <span>{product.price.toFixed(2)}</span>
          </div>
        )}
        {product.category && (
          <span className="px-3 py-1 bg-gray-100 text-gray-700 text-xs rounded-full">
            {product.category}
          </span>
        )}
      </div>
    </div>
  )
}
