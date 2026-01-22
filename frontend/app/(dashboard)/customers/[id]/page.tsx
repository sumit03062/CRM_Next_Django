'use client'

import { useQuery } from '@tanstack/react-query'
import { apiClient } from '@/lib/api-client'
import { DashboardLayout } from '@/components/layout/dashboard-layout'
import { ProtectedRoute } from '@/components/auth/protected-route'
import { useParams, useRouter } from 'next/navigation'
import { formatDate } from '@/utils/helpers'

function CustomerDetailContent() {
  const params = useParams()
  const router = useRouter()
  const customerId = params.id as string

  const { data: customerResponse, isLoading } = useQuery({
    queryKey: ['customer', customerId],
    queryFn: () => apiClient.getCustomer(customerId),
    enabled: !!customerId,
  })

  if (isLoading) {
    return <div className="text-center py-12">Loading customer details...</div>
  }

  const customerData = customerResponse?.data || customerResponse

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex justify-between items-start">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">{customerData?.name}</h1>
          <p className="text-gray-600 mt-1">{customerData?.industry || 'Industry not specified'}</p>
        </div>
        <button
          onClick={() => router.back()}
          className="text-gray-600 hover:text-gray-900"
        >
          ← Back
        </button>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Main Details */}
        <div className="lg:col-span-2 space-y-6">
          {/* Contact Info */}
          <div className="bg-white rounded-lg shadow p-6">
            <h2 className="text-lg font-semibold text-gray-900 mb-4">Company Information</h2>
            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="text-sm text-gray-600">Email</label>
                <p className="text-lg font-medium text-gray-900">{customerData?.email || 'N/A'}</p>
              </div>
              <div>
                <label className="text-sm text-gray-600">Website</label>
                <p className="text-lg font-medium text-gray-900">{customerData?.website || 'N/A'}</p>
              </div>
              <div>
                <label className="text-sm text-gray-600">Industry</label>
                <p className="text-lg font-medium text-gray-900">{customerData?.industry || 'N/A'}</p>
              </div>
              <div>
                <label className="text-sm text-gray-600">Date Added</label>
                <p className="text-lg font-medium text-gray-900">{formatDate(customerData?.created_at)}</p>
              </div>
            </div>
          </div>
        </div>

        {/* Sidebar */}
        <div className="space-y-6">
          <div className="bg-white rounded-lg shadow p-6">
            <h3 className="font-semibold text-gray-900 mb-4">Quick Actions</h3>
            <div className="space-y-3">
              <button className="w-full bg-blue-600 hover:bg-blue-700 text-white py-2 rounded-lg transition">
                + New Deal
              </button>
              <button className="w-full bg-purple-600 hover:bg-purple-700 text-white py-2 rounded-lg transition">
                + New Contact
              </button>
              <button className="w-full border border-gray-300 hover:bg-gray-50 py-2 rounded-lg transition">
                Edit Customer
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

export default function CustomerDetailPage() {
  return (
    <ProtectedRoute>
      <DashboardLayout>
        <CustomerDetailContent />
      </DashboardLayout>
    </ProtectedRoute>
  )
}
