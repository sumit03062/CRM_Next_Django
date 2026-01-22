'use client'

import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { apiClient } from '@/lib/api-client'
import { DashboardLayout } from '@/components/layout/dashboard-layout'
import { ProtectedRoute } from '@/components/auth/protected-route'
import { useParams, useRouter } from 'next/navigation'
import { formatDate, formatCurrency } from '@/utils/helpers'
import { useState } from 'react'

function LeadDetailContent() {
  const params = useParams()
  const router = useRouter()
  const leadId = params.id as string
  const queryClient = useQueryClient()
  const [showEmailModal, setShowEmailModal] = useState(false)
  const [emailType, setEmailType] = useState('')

  const { data: leadResponse, isLoading } = useQuery({
    queryKey: ['lead', leadId],
    queryFn: () => apiClient.getLead(leadId),
    enabled: !!leadId,
  })

  const { data: activitiesResponse } = useQuery({
    queryKey: ['activities', { related_entity_id: leadId }],
    queryFn: () => apiClient.getActivities({ related_entity_id: leadId }),
    enabled: !!leadId,
  })

  const lead = leadResponse?.data || leadResponse
  const activities = activitiesResponse?.data || activitiesResponse || []

  const scoreMutation = useMutation({
    mutationFn: () => apiClient.scoreLead(leadId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['lead', leadId] })
    },
  })

  const qualifyMutation = useMutation({
    mutationFn: () => apiClient.qualifyLead(leadId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['lead', leadId] })
    },
  })

  const generateEmailMutation = useMutation({
    mutationFn: (type: string) => apiClient.generateEmail(leadId, type),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['lead', leadId] })
      setShowEmailModal(false)
    },
  })

  const convertMutation = useMutation({
    mutationFn: () => apiClient.convertToCustomer(leadId),
    onSuccess: () => {
      router.push('/leads')
    },
  })

  if (isLoading) {
    return <div className="text-center py-12">Loading lead details...</div>
  }

  const leadData = lead?.data

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex justify-between items-start">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">{leadData?.title}</h1>
          <p className="text-gray-600 mt-1">{leadData?.company_name}</p>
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
            <h2 className="text-lg font-semibold text-gray-900 mb-4">Contact Information</h2>
            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="text-sm text-gray-600">Email</label>
                <p className="text-lg font-medium text-gray-900">{leadData?.email}</p>
              </div>
              <div>
                <label className="text-sm text-gray-600">Phone</label>
                <p className="text-lg font-medium text-gray-900">{leadData?.phone || 'N/A'}</p>
              </div>
              <div>
                <label className="text-sm text-gray-600">Status</label>
                <p className="text-lg font-medium text-gray-900">{leadData?.status}</p>
              </div>
              <div>
                <label className="text-sm text-gray-600">Source</label>
                <p className="text-lg font-medium text-gray-900">{leadData?.source}</p>
              </div>
            </div>
          </div>

          {/* Activities */}
          <div className="bg-white rounded-lg shadow p-6">
            <h2 className="text-lg font-semibold text-gray-900 mb-4">Activity Timeline</h2>
            <div className="space-y-3">
              {activities?.data?.length === 0 ? (
                <p className="text-gray-600">No activities yet</p>
              ) : (
                activities?.data?.slice(0, 5).map((activity: any) => (
                  <div key={activity.id} className="border-l-4 border-blue-600 pl-4 py-2">
                    <p className="font-medium text-gray-900">{activity.title}</p>
                    <p className="text-sm text-gray-600">{activity.description}</p>
                    <p className="text-xs text-gray-500 mt-1">{formatDate(activity.created_at)}</p>
                  </div>
                ))
              )}
            </div>
          </div>
        </div>

        {/* Sidebar */}
        <div className="space-y-6">
          {/* AI Score */}
          <div className="bg-gradient-to-br from-blue-600 to-blue-800 text-white rounded-lg shadow p-6">
            <h3 className="font-semibold mb-4">AI Lead Score</h3>
            <div className="text-4xl font-bold mb-2">{leadData?.score || 0}</div>
            <p className="text-sm opacity-90 mb-4">{leadData?.priority} priority</p>
            <button
              onClick={() => scoreMutation.mutate()}
              disabled={scoreMutation.isPending}
              className="w-full bg-white/20 hover:bg-white/30 py-2 rounded-lg transition disabled:opacity-50"
            >
              {scoreMutation.isPending ? 'Scoring...' : 'Re-score'}
            </button>
          </div>

          {/* Qualification Status */}
          <div className="bg-white rounded-lg shadow p-6">
            <h3 className="font-semibold text-gray-900 mb-4">Qualification</h3>
            <div className="mb-4">
              <p className="text-sm text-gray-600">Status</p>
              <p className="text-lg font-bold text-gray-900">
                {leadData?.qualified ? '✓ Qualified' : '✗ Not Qualified'}
              </p>
            </div>
            {leadData?.qualification_reason && (
              <p className="text-sm text-gray-600 mb-4">{leadData.qualification_reason}</p>
            )}
            <button
              onClick={() => qualifyMutation.mutate()}
              disabled={qualifyMutation.isPending}
              className="w-full bg-blue-600 hover:bg-blue-700 text-white py-2 rounded-lg transition disabled:opacity-50"
            >
              {qualifyMutation.isPending ? 'Checking...' : 'Check Qualification'}
            </button>
          </div>

          {/* Actions */}
          <div className="bg-white rounded-lg shadow p-6 space-y-3">
            <button
              onClick={() => setShowEmailModal(true)}
              className="w-full bg-purple-600 hover:bg-purple-700 text-white py-2 rounded-lg transition"
            >
              📧 Generate Email
            </button>
            {leadData?.status !== 'converted' && (
              <button
                onClick={() => convertMutation.mutate()}
                disabled={convertMutation.isPending}
                className="w-full bg-green-600 hover:bg-green-700 text-white py-2 rounded-lg transition disabled:opacity-50"
              >
                {convertMutation.isPending ? 'Converting...' : 'Convert to Customer'}
              </button>
            )}
          </div>
        </div>
      </div>

      {/* Email Generator Modal */}
      {showEmailModal && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg shadow-xl p-8 max-w-md w-full">
            <h2 className="text-2xl font-bold text-gray-900 mb-6">Generate Email</h2>
            <div className="space-y-3">
              {['cold_outreach', 'follow_up', 'proposal', 're_engagement'].map((type) => (
                <button
                  key={type}
                  onClick={() => generateEmailMutation.mutate(type)}
                  disabled={generateEmailMutation.isPending}
                  className="w-full p-3 border border-gray-300 rounded-lg hover:bg-gray-50 transition text-left"
                >
                  {type.replace('_', ' ').toUpperCase()}
                </button>
              ))}
            </div>
            <button
              onClick={() => setShowEmailModal(false)}
              className="w-full mt-4 px-4 py-2 border border-gray-300 rounded-lg hover:bg-gray-50"
            >
              Close
            </button>
          </div>
        </div>
      )}
    </div>
  )
}

export default function LeadDetailPage() {
  return (
    <ProtectedRoute>
      <DashboardLayout>
        <LeadDetailContent />
      </DashboardLayout>
    </ProtectedRoute>
  )
}
