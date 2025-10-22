"use client"

import Link from "next/link"
import { usePathname } from "next/navigation"
import { useSupabase } from '@/components/auth/supabase-provider'

const navLinks = [
  { href: "/gallery", label: "Gallery" },
  { href: "/style-profile", label: "Style Profile" },
  { href: "/settings", label: "Settings" },
]

export function TopNav() {
  const pathname = usePathname()
  const { session, supabase } = useSupabase()

  // Hide on pages that already render their own header or auth pages
  if (pathname === "/" || pathname === "/gallery" || pathname.startsWith('/sign-') || pathname.startsWith('/onboarding')) {
    return null
  }

  return (
    <header className="sticky top-0 z-40 w-full border-b bg-background/80 backdrop-blur supports-[backdrop-filter]:bg-background/60">
      <div className="container flex h-14 items-center justify-between">
        <nav className="flex items-center gap-4 text-sm">
          <Link href="/gallery" className="font-semibold mr-2">Podna</Link>
          {navLinks.map((link) => {
            const active = pathname === link.href
            return (
              <Link
                key={link.href}
                href={link.href}
                className={`px-2 py-1 rounded-md hover:bg-secondary ${active ? "font-medium" : "text-muted-foreground"}`}
              >
                {link.label}
              </Link>
            )
          })}
        </nav>
        {session ? (
          <button
            onClick={async () => { await supabase.auth.signOut(); window.location.href = '/sign-in' }}
            className="px-3 py-1.5 rounded-md border text-sm hover:bg-secondary"
          >
            Sign out
          </button>
        ) : (
          <div className="flex items-center gap-2">
            <Link href="/sign-in" className="px-3 py-1.5 rounded-md border text-sm hover:bg-secondary">Sign in</Link>
            <Link href="/sign-up" className="px-3 py-1.5 rounded-md bg-primary text-primary-foreground text-sm hover:opacity-90">
              Sign up
            </Link>
          </div>
        )}
      </div>
    </header>
  )
}
