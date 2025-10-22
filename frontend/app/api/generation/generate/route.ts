import { NextResponse } from 'next/server'
import { addGenerations } from '@/lib/mock-db'

export async function POST(req: Request) {
  const body = await req.json().catch(() => ({}))
  const { mode = 'exploratory', prompt = '', count = 4, num_images } = body || {}
  const n = Number(num_images ?? count) || 4
  const now = new Date().toISOString()

  const items = Array.from({ length: Math.min(n, 12) }).map((_, i) => ({
    id: `${Date.now()}_${Math.random().toString(36).slice(2)}`,
    user_id: 'demo',
    prompt_id: 'demo_prompt',
    provider: 'mock',
    params: { mode, prompt },
    url: `https://images.unsplash.com/photo-1512436991641-6745cdb1723f?q=80&w=1600&auto=format&fit=crop&ixlib=rb-4.0.3&ixid=Mnwx${i}`,
    width: 1600,
    height: 2000,
    created_at: now,
    prompt: { id: 'p', user_id: 'demo', text: prompt || 'Exploratory mix', created_at: now },
    liked: false,
    prompt_text: prompt || 'Exploratory mix',
  }))

  addGenerations(items as any)
  return NextResponse.json({ created: items.length })
}