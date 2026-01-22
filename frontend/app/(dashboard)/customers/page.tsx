'use client'

import { useQuery } from '@tanstack/react-query'
import { apiClient } from '@/lib/api-client'
import { DashboardLayout } from '@/components/layout/dashboard-layout'
import { ProtectedRoute } from '@/components/auth/protected-route'
import Link from 'next/link'
import { formatDate } from '@/utils/helpers'

function CustomersContent() {
  const { data: customersResponse, isLoading } = useQuery({
    queryKey: ['customers'],
    queryFn: () => apiClient.getCustomers(),
  })

  const customers = customersResponse?.data || customersResponse || []

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex justify-between items-center">
        <h1 className="text-3xl font-bold text-gray-900">Customers</h1>
        <button className="bg-blue-600 hover:bg-blue-700 text-white px-6 py-2 rounded-lg transition">
          + New Customer
        </button>
      </div>

      {/* Customers Table */}
      <div className="bg-white rounded-lg shadow overflow-hidden">
        {isLoading ? (
          <div className="p-8 text-center">Loading customers...</div>
        ) : customers?.length === 0 ? (
          <div className="p-8 text-center text-gray-600">No customers found</div>
        ) : (
          <table className="w-full">
            <thead className="bg-gray-50 border-b">
              <tr>
                <th className="px-6 py-3 text-left text-sm font-semibold text-gray-900">Name</th>
                <th className="px-6 py-3 text-left text-sm font-semibold text-gray-900">Email</th>
                <th className="px-6 py-3 text-left text-sm font-semibold text-gray-900">Industry</th>
                <th className="px-6 py-3 text-left text-sm font-semibold text-gray-900">Date Added</th>
                <th className="px-6 py-3 text-right text-sm font-semibold text-gray-900">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y">
              {customers?.map((customer: any) => (
                <tr key={customer.id} className="hover:bg-gray-50">
                  <td className="px-6 py-4 text-sm text-gray-900 font-medium">{customer.name}</td>
                  <td className="px-6 py-4 text-sm text-gray-600">{customer.email || 'N/A'}</td>
                  <td className="px-6 py-4 text-sm text-gray-600">{customer.industry || 'N/A'}</td>
                  <td className="px-6 py-4 text-sm text-gray-600">{formatDate(customer.created_at)}</td>
                  <td className="px-6 py-4 text-right">
                    <Link
                      href={`/customers/${customer.id}`}
                      className="text-blue-600 hover:underline text-sm font-medium"
                    >
                      View
                    </Link>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  )
}

export default function CustomersPage() {
  return (
    <ProtectedRoute>
      <DashboardLayout>
        <CustomersContent />
      </DashboardLayout>
    </ProtectedRoute>
  )
}
