'use client'

import { useQuery } from '@tanstack/react-query'
import { apiClient } from '@/lib/api-client'
import { DashboardLayout } from '@/components/layout/dashboard-layout'
import { ProtectedRoute } from '@/components/auth/protected-route'
import { formatCurrency, formatDate } from '@/utils/helpers'

function ReportsContent() {
  const { data: leadReportResponse } = useQuery({
    queryKey: ['reports', 'leads'],
    queryFn: () => apiClient.getLeadReport(),
  })

  const { data: dealReportResponse } = useQuery({
    queryKey: ['reports', 'deals'],
    queryFn: () => apiClient.getDealReport(),
  })

  const { data: revenueReportResponse } = useQuery({
    queryKey: ['reports', 'revenue'],
    queryFn: () => apiClient.getRevenueReport(),
  })

  const leadReport = leadReportResponse?.data || leadReportResponse || []
  const dealReport = dealReportResponse?.data || dealReportResponse || []
  const revenueReport = revenueReportResponse?.data || revenueReportResponse || []

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex justify-between items-center">
        <h1 className="text-3xl font-bold text-gray-900">Reports & Analytics</h1>
        <button className="bg-blue-600 hover:bg-blue-700 text-white px-6 py-2 rounded-lg transition">
          📥 Export CSV
        </button>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Lead Report */}
        <div className="bg-white rounded-lg shadow p-6">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">Leads by Status</h2>
          <div className="space-y-3">
            {leadReport?.map((item: any) => (
              <div key={item.category} className="flex items-center justify-between">
                <span className="text-sm text-gray-600">{item.category}</span>
                <div className="flex items-center space-x-2">
                  <div className="w-24 h-2 bg-gray-200 rounded-full overflow-hidden">
                    <div
                      className="h-full bg-blue-600"
                      style={{ width: `${item.percentage}%` }}
                    ></div>
                  </div>
                  <span className="text-sm font-semibold text-gray-900">{item.value}</span>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Deal Report */}
        <div className="bg-white rounded-lg shadow p-6">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">Deals by Stage</h2>
          <div className="space-y-3">
            {dealReport?.data?.map((item: any) => (
              <div key={item.category} className="flex items-center justify-between">
                <span className="text-sm text-gray-600">{item.category}</span>
                <div className="flex items-center space-x-2">
                  <div className="w-24 h-2 bg-gray-200 rounded-full overflow-hidden">
                    <div
                      className="h-full bg-green-600"
                      style={{ width: `${item.percentage}%` }}
                    ></div>
                  </div>
                  <span className="text-sm font-semibold text-gray-900">{formatCurrency(item.value)}</span>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Revenue Report */}
        <div className="bg-white rounded-lg shadow p-6">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">Revenue by Month</h2>
          <div className="space-y-3">
            {revenueReport?.data?.slice(-6).map((item: any) => (
              <div key={item.category} className="flex items-center justify-between">
                <span className="text-sm text-gray-600">{item.category}</span>
                <span className="text-sm font-semibold text-gray-900">{formatCurrency(item.value)}</span>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Summary Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <div className="bg-white p-6 rounded-lg shadow">
          <p className="text-gray-600 text-sm">Avg Deal Size</p>
          <p className="text-2xl font-bold text-gray-900 mt-2">₹45,000</p>
        </div>
        <div className="bg-white p-6 rounded-lg shadow">
          <p className="text-gray-600 text-sm">Conversion Rate</p>
          <p className="text-2xl font-bold text-gray-900 mt-2">32%</p>
        </div>
        <div className="bg-white p-6 rounded-lg shadow">
          <p className="text-gray-600 text-sm">Sales Cycle</p>
          <p className="text-2xl font-bold text-gray-900 mt-2">45 days</p>
        </div>
        <div className="bg-white p-6 rounded-lg shadow">
          <p className="text-gray-600 text-sm">Win Rate</p>
          <p className="text-2xl font-bold text-gray-900 mt-2">68%</p>
        </div>
      </div>
    </div>
  )
}

export default function ReportsPage() {
  return (
    <ProtectedRoute>
      <DashboardLayout>
        <ReportsContent />
      </DashboardLayout>
    </ProtectedRoute>
  )
}
