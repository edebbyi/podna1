import { NextResponse } from 'next/server'
import { listGenerations, seedIfEmpty } from '@/lib/mock-db'

export async function GET(req: Request) {
  const { searchParams } = new URL(req.url)
  const likedOnly = searchParams.get('liked_only') === 'true'
  seedIfEmpty()
  const data = listGenerations({ liked_only: likedOnly })
  return NextResponse.json(data)
}