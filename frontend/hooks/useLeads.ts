// frontend/hooks/useLeads.ts
/**
 * React Query hooks for Lead management
 */

import { useQuery, useMutation, useQueryClient, UseQueryResult, UseMutationResult } from '@tanstack/react-query'
import { apiClient } from '@/lib/api-client'

interface Lead {
  id: string
  title: string
  status: string
  score: number
  priority: string
  [key: string]: any
}

interface LeadFilters {
  [key: string]: any
}

export const useLeads = (filters?: LeadFilters): UseQueryResult<Lead[], Error> => {
  return useQuery({
    queryKey: ['leads', filters],
    queryFn: () => apiClient.getLeads(filters),
    select: (res: any) => res.data,
  })
}

export const useLead = (id: string): UseQueryResult<Lead, Error> => {
  return useQuery({
    queryKey: ['lead', id],
    queryFn: () => apiClient.getLead(id),
    select: (res: any) => res.data,
    enabled: !!id,
  })
}

export const useCreateLead = (): UseMutationResult<any, Error, any, unknown> => {
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: (data: any) => apiClient.createLead(data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['leads'] })
    },
  })
}

export const useUpdateLead = (): UseMutationResult<any, Error, { id: string; data: any }, unknown> => {
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: ({ id, data }: { id: string; data: any }) =>
      apiClient.updateLead(id, data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['leads'] })
    },
  })
}

export const useScoreLead = (): UseMutationResult<any, Error, string, unknown> => {
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: (id: string) => apiClient.scoreLead(id),
    onSuccess: (_: any, id: string) => {
      queryClient.invalidateQueries({ queryKey: ['lead', id] })
    },
  })
}

export const useQualifyLead = (): UseMutationResult<any, Error, string, unknown> => {
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: (id: string) => apiClient.qualifyLead(id),
    onSuccess: (_: any, id: string) => {
      queryClient.invalidateQueries({ queryKey: ['lead', id] })
    },
  })
}

export const useFindDuplicates = (): UseMutationResult<any, Error, string, unknown> => {
  return useMutation({
    mutationFn: (id: string) => apiClient.findDuplicates(id),
  })
}

export const useConvertToCustomer = (): UseMutationResult<any, Error, string, unknown> => {
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: (id: string) => apiClient.convertToCustomer(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['leads'] })
    },
  })
}
