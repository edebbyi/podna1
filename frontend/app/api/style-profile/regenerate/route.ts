import { NextResponse } from 'next/server'

let lastUpdated = new Date().toISOString()

export async function POST() {
  lastUpdated = new Date().toISOString()
  return NextResponse.json({ ok: true, updated_at: lastUpdated })
}