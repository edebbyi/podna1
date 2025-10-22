import { NextResponse } from 'next/server'
import { setLiked } from '@/lib/mock-db'

export async function POST(req: Request) {
  const body = await req.json()
  const item = setLiked(body.generation_id, true)
  return NextResponse.json({ ok: !!item })
}