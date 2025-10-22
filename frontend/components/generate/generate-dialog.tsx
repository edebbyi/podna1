'use client'

import { useState } from 'react'
import { motion } from 'framer-motion'
import { X, Sparkles, Loader2 } from 'lucide-react'
import { Button } from '@/components/ui/button'
import { api } from '@/lib/api'

interface GenerateDialogProps {
  open: boolean
  onOpenChange: (open: boolean) => void
  onComplete: () => void
}

export function GenerateDialog({ open, onOpenChange, onComplete }: GenerateDialogProps) {
  const [mode, setMode] = useState<'exploratory' | 'targeted'>('exploratory')
  const [prompt, setPrompt] = useState('')
  const [count, setCount] = useState(4)
  const [isGenerating, setIsGenerating] = useState(false)

  if (!open) return null

  const handleGenerate = async () => {
    try {
      setIsGenerating(true)

      await api.generateImages({
        mode,
        prompt: mode === 'targeted' ? prompt : undefined,
        count,
      })

      // Wait a bit for the generation to process
      await new Promise((resolve) => setTimeout(resolve, 1500))

      onComplete()
      onOpenChange(false)
    } catch (error) {
      console.error('Failed to generate images:', error)
      alert('Failed to generate images. Please try again.')
    } finally {
      setIsGenerating(false)
    }
  }

  return (
    <div className="fixed inset-0 z-50 bg-black/50 flex items-center justify-center p-4">
      <motion.div
        initial={{ scale: 0.9, opacity: 0 }}
        animate={{ scale: 1, opacity: 1 }}
        className="bg-background rounded-lg shadow-lg max-w-2xl w-full p-6"
        onClick={(e) => e.stopPropagation()}
      >
        {/* Header */}
        <div className="flex items-center justify-between mb-6">
          <div className="flex items-center gap-2">
            <Sparkles className="h-6 w-6" />
            <h2 className="text-2xl font-bold">Generate Images</h2>
          </div>
          <Button
            variant="ghost"
            size="icon"
            onClick={() => onOpenChange(false)}
            disabled={isGenerating}
          >
            <X className="h-5 w-5" />
          </Button>
        </div>

        {/* Mode selection */}
        <div className="mb-6">
          <label className="text-sm font-medium mb-3 block">Generation Mode</label>
          <div className="grid grid-cols-2 gap-4">
            <button
              onClick={() => setMode('exploratory')}
              className={`p-4 rounded-lg border-2 transition-colors ${
                mode === 'exploratory'
                  ? 'border-primary bg-primary/10'
                  : 'border-border hover:border-primary/50'
              }`}
            >
              <div className="font-medium mb-2">Exploratory</div>
              <div className="text-sm text-muted-foreground">
                Generate diverse variations based on your style profile
              </div>
            </button>

            <button
              onClick={() => setMode('targeted')}
              className={`p-4 rounded-lg border-2 transition-colors ${
                mode === 'targeted'
                  ? 'border-primary bg-primary/10'
                  : 'border-border hover:border-primary/50'
              }`}
            >
              <div className="font-medium mb-2">Targeted</div>
              <div className="text-sm text-muted-foreground">
                Generate specific images from your description
              </div>
            </button>
          </div>
        </div>

        {/* Prompt (only for targeted mode) */}
        {mode === 'targeted' && (
          <div className="mb-6">
            <label className="text-sm font-medium mb-2 block">Describe what you want</label>
            <textarea
              value={prompt}
              onChange={(e) => setPrompt(e.target.value)}
              placeholder="E.g., a flowing silk evening gown in midnight blue with delicate beading..."
              className="w-full p-3 rounded-lg border bg-background min-h-[120px] resize-none"
              disabled={isGenerating}
            />
          </div>
        )}

        {/* Count */}
        <div className="mb-6">
          <label className="text-sm font-medium mb-2 block">Number of images</label>
          <div className="flex gap-2">
            {[1, 2, 4, 6, 8].map((num) => (
              <button
                key={num}
                onClick={() => setCount(num)}
                disabled={isGenerating}
                className={`px-4 py-2 rounded-lg border transition-colors ${
                  count === num
                    ? 'border-primary bg-primary text-primary-foreground'
                    : 'border-border hover:border-primary/50'
                }`}
              >
                {num}
              </button>
            ))}
          </div>
          <p className="text-xs text-muted-foreground mt-2">
            Each image costs approximately $0.15-0.20
          </p>
        </div>

        {/* Actions */}
        <div className="flex gap-3 justify-end">
          <Button
            variant="outline"
            onClick={() => onOpenChange(false)}
            disabled={isGenerating}
          >
            Cancel
          </Button>
          <Button onClick={handleGenerate} disabled={isGenerating}>
            {isGenerating ? (
              <>
                <Loader2 className="h-4 w-4 mr-2 animate-spin" />
                Generating...
              </>
            ) : (
              <>
                <Sparkles className="h-4 w-4 mr-2" />
                Generate {count} {count === 1 ? 'Image' : 'Images'}
              </>
            )}
          </Button>
        </div>
      </motion.div>
    </div>
  )
}
