'use client'

import { Tenant } from '@/lib/api'
import { ShoppingBag } from 'lucide-react'

interface HeaderProps {
  tenant?: Tenant
}

export function Header({ tenant }: HeaderProps) {
  return (
    <header className="bg-white shadow-sm border-b border-gray-200">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex justify-between items-center py-4">
          <div className="flex items-center space-x-3">
            <ShoppingBag className="h-8 w-8 text-primary-600" />
            <div>
              <h1 className="text-xl font-bold text-gray-900">Parcel</h1>
              {tenant && (
                <p className="text-sm text-gray-500">{tenant.name}</p>
              )}
            </div>
          </div>
          
          <div className="flex items-center space-x-4">
            {tenant && (
              <div className="text-right">
                <div className="text-sm font-medium text-gray-900">
                  Plan: {tenant.plan}
                </div>
                <div className="text-xs text-gray-500">
                  Tenant ID: {tenant.tenant_id}
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </header>
  )
}
