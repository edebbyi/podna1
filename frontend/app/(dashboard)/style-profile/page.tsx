'use client'

import { useQuery, useMutation } from '@tanstack/react-query'
import { Button } from '@/components/ui/button'
import { api } from '@/lib/api'

export default function StyleProfilePage() {
  const { data, isLoading, refetch } = useQuery({
    queryKey: ['style-profile'],
    queryFn: () => api.getStyleProfile(),
  })

  const regen = useMutation({
    mutationFn: () => api.regenerateStyleProfile(),
    onSuccess: () => refetch(),
  })

  return (
    <div className="container py-8">
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-2xl font-bold">Your Style Profile</h1>
        <Button onClick={() => regen.mutate()} disabled={regen.isPending}>
          {regen.isPending ? 'Regenerating...' : 'Regenerate'}
        </Button>
      </div>

      {isLoading ? (
        <div className="text-muted-foreground">Loading...</div>
      ) : !data ? (
        <div className="text-muted-foreground">No style profile yet.</div>
      ) : (
        <div className="bg-card border rounded-xl p-6 overflow-auto">
          <pre className="text-sm whitespace-pre-wrap">{JSON.stringify(data, null, 2)}</pre>
        </div>
      )}
    </div>
  )
}