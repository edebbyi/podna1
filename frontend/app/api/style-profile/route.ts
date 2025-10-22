import { NextResponse } from 'next/server'

let lastUpdated = new Date().toISOString()

export async function GET() {
  const data = {
    id: 'demo_profile',
    user_id: 'demo',
    clusters: [
      { name: 'Minimalist', weight: 0.6, signature: ['clean lines', 'neutral palette', 'tailored'] },
      { name: 'Editorial', weight: 0.4, signature: ['bold silhouette', 'avant-garde details'] },
    ],
    summary_text: 'Clean minimalist aesthetic with editorial moments',
    updated_at: lastUpdated,
    version: 1,
  }
  return NextResponse.json(data)
}