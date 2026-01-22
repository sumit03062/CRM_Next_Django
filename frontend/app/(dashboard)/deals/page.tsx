'use client'

import { useQuery } from '@tanstack/react-query'
import { apiClient } from '@/lib/api-client'
import { DashboardLayout } from '@/components/layout/dashboard-layout'
import { ProtectedRoute } from '@/components/auth/protected-route'
import { formatCurrency } from '@/utils/helpers'

function DealsContent() {
  const { data: dealsResponse, isLoading } = useQuery({
    queryKey: ['deals'],
    queryFn: () => apiClient.getDeals(),
  })

  const { data: stages } = useQuery({
    queryKey: ['deal-stages'],
    queryFn: () => apiClient.getPipeline(),
  })

  // Extract deals from response data
  const deals = dealsResponse?.data || dealsResponse || []

  if (isLoading) {
    return <div className="text-center py-12">Loading deals...</div>
  }

  // Group deals by stage
  const dealsByStage: { [key: string]: any[] } = {}
  deals.forEach((deal: any) => {
    if (!dealsByStage[deal.stage_name]) {
      dealsByStage[deal.stage_name] = []
    }
    dealsByStage[deal.stage_name].push(deal)
  })

  // Calculate total value
  const totalValue = deals.reduce((sum: number, deal: any) => sum + (deal.value || 0), 0) || 0

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Deal Pipeline</h1>
          <p className="text-gray-600 mt-1">Total Pipeline Value: {formatCurrency(totalValue)}</p>
        </div>
        <button className="bg-blue-600 hover:bg-blue-700 text-white px-6 py-2 rounded-lg transition">
          + New Deal
        </button>
      </div>

      {/* Kanban Board */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 pb-6">
        {['Qualification', 'Proposal', 'Negotiation', 'Closure'].map((stage) => (
          <div key={stage} className="bg-gray-100 rounded-lg p-4 min-h-96">
            <h3 className="font-semibold text-gray-900 mb-4">{stage}</h3>
            <div className="space-y-3">
              {dealsByStage[stage]?.map((deal: any) => (
                <div
                  key={deal.id}
                  className="bg-white rounded-lg p-4 shadow-sm hover:shadow-md transition cursor-move"
                >
                  <h4 className="font-medium text-gray-900 text-sm">{deal.title}</h4>
                  <p className="text-xs text-gray-600 mt-1">{deal.customer_name}</p>
                  <div className="mt-3 flex items-center justify-between">
                    <span className="text-sm font-bold text-gray-900">
                      {formatCurrency(deal.value || 0)}
                    </span>
                    <span className="text-xs bg-blue-100 text-blue-800 px-2 py-1 rounded">
                      {Math.round(deal.probability || 0)}%
                    </span>
                  </div>
                  {deal.risk_level === 'high' && (
                    <div className="mt-2 text-xs text-red-600 font-medium">⚠️ At Risk</div>
                  )}
                </div>
              ))}
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}

export default function DealsPage() {
  return (
    <ProtectedRoute>
      <DashboardLayout>
        <DealsContent />
      </DashboardLayout>
    </ProtectedRoute>
  )
}
