'use client'

import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { apiClient } from '@/lib/api-client'
import { DashboardLayout } from '@/components/layout/dashboard-layout'
import { ProtectedRoute } from '@/components/auth/protected-route'
import { formatDate, getStatusColor } from '@/utils/helpers'

function TasksContent() {
  const [filters, setFilters] = useState({ status: 'open' })
  const queryClient = useQueryClient()

  const { data: tasksResponse, isLoading } = useQuery({
    queryKey: ['tasks', filters],
    queryFn: () => apiClient.getTasks(filters),
  })

  const tasks = tasksResponse?.data || tasksResponse || []

  const completeMutation = useMutation({
    mutationFn: (taskId: string) => apiClient.markTaskCompleted(taskId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['tasks'] })
    },
  })

  const handleCompleteTask = (taskId: string) => {
    completeMutation.mutate(taskId)
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex justify-between items-center">
        <h1 className="text-3xl font-bold text-gray-900">Tasks</h1>
        <button className="bg-blue-600 hover:bg-blue-700 text-white px-6 py-2 rounded-lg transition">
          + New Task
        </button>
      </div>

      {/* Filters */}
      <div className="bg-white p-4 rounded-lg shadow flex gap-4">
        <select
          value={filters.status}
          onChange={(e) => setFilters({ ...filters, status: e.target.value })}
          className="px-4 py-2 border border-gray-300 rounded-lg"
        >
          <option value="">All Tasks</option>
          <option value="open">Open</option>
          <option value="completed">Completed</option>
        </select>
      </div>

      {/* Tasks List */}
      <div className="space-y-3">
        {isLoading ? (
          <div className="text-center py-12">Loading tasks...</div>
        ) : tasks?.length === 0 ? (
          <div className="text-center py-12 text-gray-600">No tasks found</div>
        ) : (
          tasks?.map((task: any) => (
            <div
              key={task.id}
              className="bg-white p-4 rounded-lg shadow flex items-center justify-between hover:shadow-md transition"
            >
              <div className="flex items-center space-x-4 flex-1">
                <input
                  type="checkbox"
                  checked={task.status === 'completed'}
                  onChange={() => handleCompleteTask(task.id)}
                  className="w-5 h-5 text-blue-600 rounded cursor-pointer"
                />
                <div className="flex-1">
                  <h3 className={`font-medium ${task.status === 'completed' ? 'line-through text-gray-600' : 'text-gray-900'}`}>
                    {task.title}
                  </h3>
                  {task.description && (
                    <p className="text-sm text-gray-600 mt-1">{task.description}</p>
                  )}
                </div>
              </div>

              <div className="flex items-center space-x-4">
                <span className={`px-3 py-1 rounded-full text-xs font-medium ${
                  task.priority === 'high' ? 'bg-red-100 text-red-800' :
                  task.priority === 'normal' ? 'bg-blue-100 text-blue-800' :
                  'bg-green-100 text-green-800'
                }`}>
                  {task.priority}
                </span>
                <span className="text-sm text-gray-600 whitespace-nowrap">
                  {formatDate(task.due_date)}
                </span>
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  )
}

export default function TasksPage() {
  return (
    <ProtectedRoute>
      <DashboardLayout>
        <TasksContent />
      </DashboardLayout>
    </ProtectedRoute>
  )
}
