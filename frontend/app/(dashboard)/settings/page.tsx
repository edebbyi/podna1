'use client'

import { useState } from 'react'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'

export default function SettingsPage() {
  const [profile, setProfile] = useState({ displayName: '', email: 'user@example.com' })
  const [prefs, setPrefs] = useState({ weeklyDigest: true, productUpdates: true })

  return (
    <div className="container py-8">
      <h1 className="text-2xl font-bold mb-6">Settings</h1>

      <div className="grid gap-6 max-w-2xl">
        <section className="bg-card border rounded-xl p-6">
          <h2 className="font-semibold mb-4">Profile</h2>
          <div className="space-y-4">
            <div className="space-y-2">
              <Label htmlFor="displayName">Display Name</Label>
              <Input id="displayName" value={profile.displayName} onChange={(e) => setProfile({ ...profile, displayName: e.target.value })} />
            </div>
            <div className="space-y-2">
              <Label htmlFor="email">Email</Label>
              <Input id="email" value={profile.email} disabled />
            </div>
            <Button className="mt-2 w-fit">Save Profile</Button>
          </div>
        </section>

        <section className="bg-card border rounded-xl p-6">
          <h2 className="font-semibold mb-4">Notifications</h2>
          <div className="space-y-3 text-sm">
            <label className="flex items-center gap-3">
              <input type="checkbox" checked={prefs.weeklyDigest} onChange={(e) => setPrefs({ ...prefs, weeklyDigest: e.target.checked })} />
              Weekly design digest
            </label>
            <label className="flex items-center gap-3">
              <input type="checkbox" checked={prefs.productUpdates} onChange={(e) => setPrefs({ ...prefs, productUpdates: e.target.checked })} />
              Product updates
            </label>
          </div>
          <Button className="mt-4 w-fit">Save Preferences</Button>
        </section>
      </div>
    </div>
  )
}