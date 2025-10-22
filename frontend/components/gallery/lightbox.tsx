'use client'

import { useEffect, useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { X, ChevronLeft, ChevronRight, Heart, ThumbsDown, Download } from 'lucide-react'
import { Button } from '@/components/ui/button'
import { api } from '@/lib/api'
import type { Generation } from '@/types'
import Image from 'next/image'

interface LightboxProps {
  generation: Generation
  onClose: () => void
  onNavigate: (direction: 'prev' | 'next') => void
  onRefetch: () => void
}

export function Lightbox({ generation, onClose, onNavigate, onRefetch }: LightboxProps) {
  const [liked, setLiked] = useState(false)
  const [disliked, setDisliked] = useState(false)

  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.key === 'Escape') onClose()
      if (e.key === 'ArrowLeft') onNavigate('prev')
      if (e.key === 'ArrowRight') onNavigate('next')
    }

    window.addEventListener('keydown', handleKeyDown)
    return () => window.removeEventListener('keydown', handleKeyDown)
  }, [onClose, onNavigate])

  const handleFeedback = async (type: 'like' | 'dislike') => {
    try {
      await api.submitFeedback({
        generation_id: generation.id,
        type,
      })

      if (type === 'like') {
        setLiked(!liked)
        if (disliked) setDisliked(false)
      } else {
        setDisliked(!disliked)
        if (liked) setLiked(false)
      }

      onRefetch()
    } catch (error) {
      console.error('Failed to submit feedback:', error)
    }
  }

  const handleDownload = () => {
    const link = document.createElement('a')
    link.href = generation.url_upscaled || generation.url
    link.download = `podna-${generation.id}.png`
    link.click()
  }

  return (
    <AnimatePresence>
      <motion.div
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        exit={{ opacity: 0 }}
        className="fixed inset-0 z-50 bg-black/90 flex items-center justify-center"
        onClick={onClose}
      >
        {/* Close button */}
        <Button
          variant="ghost"
          size="icon"
          className="absolute top-4 right-4 text-white hover:bg-white/10"
          onClick={onClose}
        >
          <X className="h-6 w-6" />
        </Button>

        {/* Navigation buttons */}
        <Button
          variant="ghost"
          size="icon"
          className="absolute left-4 top-1/2 -translate-y-1/2 text-white hover:bg-white/10"
          onClick={(e) => {
            e.stopPropagation()
            onNavigate('prev')
          }}
        >
          <ChevronLeft className="h-8 w-8" />
        </Button>

        <Button
          variant="ghost"
          size="icon"
          className="absolute right-4 top-1/2 -translate-y-1/2 text-white hover:bg-white/10"
          onClick={(e) => {
            e.stopPropagation()
            onNavigate('next')
          }}
        >
          <ChevronRight className="h-8 w-8" />
        </Button>

        {/* Image and info */}
        <div
          className="max-w-7xl max-h-[90vh] flex gap-8 px-4"
          onClick={(e) => e.stopPropagation()}
        >
          {/* Image */}
          <motion.div
            initial={{ scale: 0.9, opacity: 0 }}
            animate={{ scale: 1, opacity: 1 }}
            className="relative flex-shrink-0"
          >
            <Image
              src={generation.url_upscaled || generation.url}
              alt={generation.prompt?.text || 'Generated image'}
              width={generation.width || 1024}
              height={generation.height || 1024}
              className="max-h-[85vh] w-auto object-contain rounded-lg"
            />
          </motion.div>

          {/* Info panel */}
          <div className="flex flex-col gap-4 text-white max-w-md overflow-y-auto">
            <div>
              <h3 className="text-sm font-medium text-gray-400 mb-2">Prompt</h3>
              <p className="text-sm">{generation.prompt?.text || 'No prompt available'}</p>
            </div>

            <div className="flex gap-2">
              <Button
                variant={liked ? 'default' : 'outline'}
                size="sm"
                onClick={() => handleFeedback('like')}
                className="flex-1"
              >
                <Heart className={`h-4 w-4 mr-2 ${liked ? 'fill-current' : ''}`} />
                Like
              </Button>

              <Button
                variant={disliked ? 'default' : 'outline'}
                size="sm"
                onClick={() => handleFeedback('dislike')}
                className="flex-1"
              >
                <ThumbsDown className={`h-4 w-4 mr-2 ${disliked ? 'fill-current' : ''}`} />
                Dislike
              </Button>

              <Button
                variant="outline"
                size="icon"
                onClick={handleDownload}
              >
                <Download className="h-4 w-4" />
              </Button>
            </div>

            {generation.prompt?.json_spec && (
              <div>
                <h3 className="text-sm font-medium text-gray-400 mb-2">Details</h3>
                <div className="text-xs space-y-1">
                  {Object.entries(generation.prompt.json_spec).map(([key, value]) => (
                    <div key={key} className="flex gap-2">
                      <span className="text-gray-400 capitalize">{key.replace(/_/g, ' ')}:</span>
                      <span>{String(value)}</span>
                    </div>
                  ))}
                </div>
              </div>
            )}

            <div>
              <h3 className="text-sm font-medium text-gray-400 mb-2">Technical Info</h3>
              <div className="text-xs space-y-1 text-gray-300">
                <div>Provider: {generation.provider}</div>
                {generation.seed && <div>Seed: {generation.seed}</div>}
                <div>
                  Dimensions: {generation.width} × {generation.height}
                </div>
                {generation.cost_cents && (
                  <div>Cost: ${(generation.cost_cents / 100).toFixed(2)}</div>
                )}
              </div>
            </div>
          </div>
        </div>
      </motion.div>
    </AnimatePresence>
  )
}
