import type { Generation } from '@/types'

// Simple in-memory mock DB for dev/testing
// Note: resets on server restart or hot reload

export type GalleryItem = Generation & { liked?: boolean; prompt_text?: string }

const db = {
  generations: [] as GalleryItem[],
}

export function listGenerations({ liked_only = false }: { liked_only?: boolean } = {}) {
  return liked_only ? db.generations.filter((g) => g.liked) : db.generations
}

export function addGenerations(items: GalleryItem[]) {
  db.generations.unshift(...items)
}

export function setLiked(id: string, liked: boolean) {
  const item = db.generations.find((g) => g.id === id)
  if (item) item.liked = liked
  return item
}

export function seedIfEmpty() {
  if (db.generations.length > 0) return
  const now = new Date().toISOString()
  const sample: GalleryItem[] = Array.from({ length: 6 }).map((_, i) => ({
    id: `${Date.now()}_${i}`,
    user_id: 'demo',
    prompt_id: 'demo_prompt',
    provider: 'mock',
    params: {},
    url: `https://images.unsplash.com/photo-1520978785374-5d965326829a?q=80&w=1600&auto=format&fit=crop&ixlib=rb-4.0.3&ixid=Mnwx`,
    width: 1600,
    height: 900,
    seed: i,
    cost_cents: 0,
    created_at: now,
    prompt: { id: 'p', user_id: 'demo', text: 'Minimalist editorial look', created_at: now },
    liked: i % 3 === 0,
    prompt_text: 'Minimalist editorial look',
  }))
  addGenerations(sample)
}