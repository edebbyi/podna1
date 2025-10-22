'use client'

import { createContext, useContext, useEffect, useMemo, useState } from 'react'
import type { Session, SupabaseClient } from '@supabase/supabase-js'
import { createBrowserClient } from '@supabase/ssr'

interface SupabaseContextValue {
  supabase: SupabaseClient | any
  session: Session | null
  loading: boolean
  isMock: boolean
}

const SupabaseCtx = createContext<SupabaseContextValue | undefined>(undefined)

function createMockSupabase() {
  return {
    auth: {
      async signUp() {
        return { data: { user: { id: 'mock' }, session: { access_token: 'mock' } }, error: null }
      },
      async signInWithPassword() {
        return { data: { user: { id: 'mock' }, session: { access_token: 'mock' } }, error: null }
      },
      async signOut() {
        return { error: null }
      },
      async getSession() {
        return { data: { session: null }, error: null }
      },
      onAuthStateChange() {
        return { data: { subscription: { unsubscribe() {} } } }
      },
      async getUser() {
        return { data: { user: null }, error: null }
      },
    },
  }
}

export function SupabaseProvider({ children }: { children: React.ReactNode }) {
  const isMock =
    !process.env.NEXT_PUBLIC_SUPABASE_URL ||
    !process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY ||
    process.env.NEXT_PUBLIC_DISABLE_AUTH === 'true'

  const supabase: any = useMemo(
    () =>
      isMock
        ? createMockSupabase()
        : createBrowserClient(
            process.env.NEXT_PUBLIC_SUPABASE_URL as string,
            process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY as string
          ),
    [isMock]
  )

  const [session, setSession] = useState<Session | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    let mounted = true
    ;(async () => {
      try {
        const { data } = await supabase.auth.getSession()
        if (mounted) setSession(data?.session ?? null)
      } finally {
        if (mounted) setLoading(false)
      }
    })()
    const { data: sub } = supabase.auth.onAuthStateChange?.((_evt: any, sess: any) => {
      setSession(sess)
    }) || { data: { subscription: { unsubscribe() {} } } }
    return () => {
      mounted = false
      sub.subscription.unsubscribe()
    }
  }, [supabase])

  return (
    <SupabaseCtx.Provider value={{ supabase, session, loading, isMock }}>
      {children}
    </SupabaseCtx.Provider>
  )
}

export function useSupabase() {
  const ctx = useContext(SupabaseCtx)
  if (!ctx) throw new Error('useSupabase must be used within SupabaseProvider')
  return ctx
}
