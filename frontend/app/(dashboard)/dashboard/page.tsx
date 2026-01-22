'use client'

import { useAuth } from '@/lib/auth-context'
import { useQuery } from '@tanstack/react-query'
import { apiClient } from '@/lib/api-client'
import { DashboardLayout } from '@/components/layout/dashboard-layout'
import { ProtectedRoute } from '@/components/auth/protected-route'
import { formatCurrency } from '@/utils/helpers'

function DashboardContent() {
  const { user } = useAuth()

  // Fetch dashboard stats
  const { data: stats, isLoading } = useQuery({
    queryKey: ['dashboard-stats'],
    queryFn: async () => {
      // Placeholder - would be replaced with actual API call
      return {
        total_leads: 245,
        total_deals: 42,
        total_revenue: 2500000,
        active_users: 12,
        at_risk_deals: 5,
        hot_leads: 18,
      }
    },
  })

  const { data: leads } = useQuery({
    queryKey: ['leads', { limit: 5, ordering: '-created_at' }],
    queryFn: () => apiClient.getLeads({ limit: 5, ordering: '-created_at' }),
    select: (res: any) => res.data || res || [],
  })

  const { data: deals } = useQuery({
    queryKey: ['deals', { limit: 5, ordering: '-created_at' }],
    queryFn: () => apiClient.getDeals({ limit: 5, ordering: '-created_at' }),
    select: (res: any) => res.data || res || [],
  })

  if (isLoading) {
    return <div className="text-center py-12">Loading...</div>
  }

  return (
    <div className="space-y-6">
      {/* KPI Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="bg-white p-6 rounded-lg shadow">
          <div className="text-gray-600 text-sm font-medium">Total Leads</div>
          <div className="mt-2 text-3xl font-bold text-gray-900">{stats?.total_leads}</div>
          <div className="mt-2 text-xs text-green-600">↑ 12% from last month</div>
        </div>

        <div className="bg-white p-6 rounded-lg shadow">
          <div className="text-gray-600 text-sm font-medium">Total Deals</div>
          <div className="mt-2 text-3xl font-bold text-gray-900">{stats?.total_deals}</div>
          <div className="mt-2 text-xs text-green-600">↑ 8% from last month</div>
        </div>

        <div className="bg-white p-6 rounded-lg shadow">
          <div className="text-gray-600 text-sm font-medium">Total Revenue</div>
          <div className="mt-2 text-3xl font-bold text-gray-900">{formatCurrency(stats?.total_revenue || 0)}</div>
          <div className="mt-2 text-xs text-green-600">↑ 25% from last quarter</div>
        </div>

        <div className="bg-white p-6 rounded-lg shadow">
          <div className="text-gray-600 text-sm font-medium">At-Risk Deals</div>
          <div className="mt-2 text-3xl font-bold text-red-600">{stats?.at_risk_deals}</div>
          <div className="mt-2 text-xs text-red-600">Needs attention</div>
        </div>
      </div>

      {/* Recent Activity */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Recent Leads */}
        <div className="bg-white rounded-lg shadow p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Recent Leads</h3>
          <div className="space-y-3">
            {leads?.data?.slice(0, 5).map((lead: any) => (
              <div key={lead.id} className="flex items-center justify-between p-3 hover:bg-gray-50 rounded">
                <div>
                  <p className="font-medium text-gray-900">{lead.title}</p>
                  <p className="text-sm text-gray-600">{lead.email}</p>
                </div>
                <span className={`px-3 py-1 rounded-full text-sm font-medium ${
                  lead.priority === 'hot' ? 'bg-red-100 text-red-800' :
                  lead.priority === 'warm' ? 'bg-yellow-100 text-yellow-800' :
                  'bg-blue-100 text-blue-800'
                }`}>
                  {lead.priority}
                </span>
              </div>
            ))}
          </div>
        </div>

        {/* Recent Deals */}
        <div className="bg-white rounded-lg shadow p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Recent Deals</h3>
          <div className="space-y-3">
            {deals?.data?.slice(0, 5).map((deal: any) => (
              <div key={deal.id} className="flex items-center justify-between p-3 hover:bg-gray-50 rounded">
                <div>
                  <p className="font-medium text-gray-900">{deal.title}</p>
                  <p className="text-sm text-gray-600">{deal.stage_name}</p>
                </div>
                <span className="text-lg font-semibold text-gray-900">{formatCurrency(deal.value)}</span>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* AI Alerts */}
      <div className="bg-gradient-to-r from-purple-600 to-pink-600 rounded-lg shadow p-6 text-white">
        <div className="flex items-start space-x-4">
          <div className="text-3xl">🤖</div>
          <div className="flex-1">
            <h3 className="text-lg font-semibold mb-2">AI Assistant Insights</h3>
            <p className="text-sm opacity-90">
              You have 3 hot leads that need follow-up, 2 deals at risk, and 5 overdue tasks. 
              Ask me for specific insights!
            </p>
          </div>
        </div>
      </div>
    </div>
  )
}

export default function Dashboard() {
  return (
    <ProtectedRoute>
      <DashboardLayout>
        <DashboardContent />
      </DashboardLayout>
    </ProtectedRoute>
  )
}
