import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { api } from '@/lib/api';

const POLLING_INTERVAL = 5000; // 5 seconds

export function useStatus() {
  return useQuery({
    queryKey: ['status'],
    queryFn: api.getStatus,
    refetchInterval: POLLING_INTERVAL,
  });
}

export function useAccount() {
  return useQuery({
    queryKey: ['account'],
    queryFn: api.getAccount,
    refetchInterval: POLLING_INTERVAL,
  });
}

export function usePositions() {
  return useQuery({
    queryKey: ['positions'],
    queryFn: api.getPositions,
    refetchInterval: POLLING_INTERVAL,
  });
}

export function useOrders(limit = 25) {
  return useQuery({
    queryKey: ['orders', limit],
    queryFn: () => api.getOrders(limit),
    refetchInterval: POLLING_INTERVAL,
  });
}

export function useSignals(limit = 25) {
  return useQuery({
    queryKey: ['signals', limit],
    queryFn: () => api.getSignals(limit),
    refetchInterval: POLLING_INTERVAL,
  });
}

export function useNews(limit = 25) {
  return useQuery({
    queryKey: ['news', limit],
    queryFn: () => api.getNews(limit),
    refetchInterval: POLLING_INTERVAL,
  });
}

export function useStartAutomation() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: api.startAutomation,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['status'] });
    },
  });
}

export function useStopAutomation() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: api.stopAutomation,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['status'] });
    },
  });
}

export function useEmergencyStop() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: api.emergencyStop,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['status'] });
      queryClient.invalidateQueries({ queryKey: ['orders'] });
      queryClient.invalidateQueries({ queryKey: ['positions'] });
    },
  });
}
