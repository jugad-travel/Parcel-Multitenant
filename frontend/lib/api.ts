import axios from 'axios'

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

const apiClient = axios.create({
  baseURL: `${API_URL}/api/v1`,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Intercepteur pour ajouter le token JWT
apiClient.interceptors.request.use((config) => {
  const token = localStorage.getItem('auth_token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  
  // Ajouter le tenant_id depuis le localStorage si disponible
  const tenantId = localStorage.getItem('tenant_id')
  if (tenantId) {
    config.headers['X-Tenant-ID'] = tenantId
  }
  
  return config
})

export interface Product {
  id: string
  tenant_id: string
  title: string
  description?: string
  price?: number
  category?: string
  tags?: string[]
  images?: string[]
}

export interface Tenant {
  id: string
  tenant_id: string
  name: string
  domain?: string
  subdomain?: string
  plan: string
  is_active: boolean
}

export interface RecommendationRequest {
  product_id?: string
  query?: string
  context?: Record<string, any>
  top_k?: number
  use_llm?: boolean
}

export interface RecommendationResponse {
  product_id?: string
  recommendations: Array<{
    product_id: string
    title: string
    price?: number
    image?: string
    similarity_score: number
    llm_score?: number
  }>
  algorithm: string
  generated_reason?: string
}

export const api = {
  // Tenants
  getTenant: async (): Promise<Tenant> => {
    const response = await apiClient.get('/tenants/me')
    return response.data
  },

  // Products
  getProducts: async (params?: { skip?: number; limit?: number; category?: string }): Promise<Product[]> => {
    const response = await apiClient.get('/products', { params })
    return response.data
  },

  getProduct: async (id: string): Promise<Product> => {
    const response = await apiClient.get(`/products/${id}`)
    return response.data
  },

  createProduct: async (product: Partial<Product>): Promise<Product> => {
    const response = await apiClient.post('/products', product)
    return response.data
  },

  // Recommendations
  getRecommendations: async (request: RecommendationRequest): Promise<RecommendationResponse> => {
    const response = await apiClient.post('/recommendations', request)
    return response.data
  },

  getRecommendationStats: async () => {
    const response = await apiClient.get('/recommendations/stats')
    return response.data
  },
}
