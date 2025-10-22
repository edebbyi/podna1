'use client'

import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import Masonry from 'react-masonry-css'
import { Heart, Sparkles, Filter, X } from 'lucide-react'
import { api } from '@/lib/api'
import type { Generation } from '@/types'
import { GenerateDialog } from '@/components/generate/generate-dialog'

interface GalleryItem extends Generation { liked?: boolean; prompt_text?: string }

export default function GalleryPage() {
  const [selectedImage, setSelectedImage] = useState<GalleryItem | null>(null)
  const [showFilters, setShowFilters] = useState(false)
  const [likedOnly, setLikedOnly] = useState(false)
  const [showGenerateDialog, setShowGenerateDialog] = useState(false)

  const { data: images, isLoading, refetch } = useQuery<GalleryItem[]>({
    queryKey: ['generated-images', likedOnly],
    queryFn: async () => {
      const data = await api.listGenerations({ liked_only: likedOnly })
      return data as GalleryItem[]
    },
  })

  const handleLike = async (imageId: string) => {
    try {
      await api.likeGeneration(imageId)
      refetch()
    } catch (error) {
      console.error('Error liking image:', error)
    }
  }

  const handleDislike = async (imageId: string) => {
    try {
      await api.dislikeGeneration(imageId)
      refetch()
    } catch (error) {
      console.error('Error disliking image:', error)
    }
  }

  const breakpointColumns = {
    default: 4,
    1400: 3,
    1000: 2,
    600: 1,
  };

  return (
    <div className="min-h-screen bg-background text-foreground">
      {/* Header */}
      <header className="fixed top-0 left-0 right-0 bg-background/80 backdrop-blur-md border-b border-border z-50">
        <div className="max-w-7xl mx-auto px-6 py-4 flex items-center justify-between">
          <h1 className="text-2xl font-bold">Podna Gallery</h1>
          
          <div className="flex items-center gap-4">
            <button
              onClick={() => setShowFilters(!showFilters)}
              className="px-4 py-2 rounded-full border hover:bg-secondary flex items-center gap-2 transition"
            >
              <Filter size={18} />
              Filters
            </button>
            
            <button
              onClick={() => setShowGenerateDialog(true)}
              className="px-6 py-2 rounded-full bg-primary text-primary-foreground hover:opacity-90 flex items-center gap-2 font-medium transition"
            >
              <Sparkles size={18} />
              Generate
            </button>
          </div>
        </div>

        {/* Filter Bar */}
        {showFilters && (
          <div className="border-t border-border bg-background/60 backdrop-blur-sm">
            <div className="max-w-7xl mx-auto px-6 py-4 flex items-center gap-4">
              <label className="flex items-center gap-2 cursor-pointer text-sm">
                <input
                  type="checkbox"
                  checked={likedOnly}
                  onChange={(e) => setLikedOnly(e.target.checked)}
                  className="w-4 h-4 rounded border"
                />
                Liked Only
              </label>
            </div>
          </div>
        )}
      </header>

      {/* Main Content */}
      <main className="pt-24 px-6 pb-12">
        {isLoading ? (
          <div className="flex items-center justify-center h-96">
            <div className="animate-spin rounded-full h-12 w-12 border-2 border-border border-t-primary"></div>
          </div>
        ) : !images || images.length === 0 ? (
          <div className="flex flex-col items-center justify-center h-96 gap-4">
            <Sparkles size={48} className="opacity-40" />
            <p className="text-muted-foreground text-lg">No images yet</p>
            <button
              onClick={() => setShowGenerateDialog(true)}
              className="px-6 py-3 rounded-full bg-primary text-primary-foreground hover:opacity-90 font-medium transition"
            >
              Generate Your First Images
            </button>
          </div>
        ) : (
          <Masonry
            breakpointCols={breakpointColumns}
            className="flex gap-4 w-auto"
            columnClassName="bg-clip-padding"
          >
            {images.map((image) => (
              <div
                key={image.id}
                className="mb-4 group relative cursor-pointer"
                onClick={() => setSelectedImage(image)}
              >
                <div className="relative overflow-hidden rounded-lg bg-muted">
                  <img
                    src={image.url}
                    alt={image.prompt_text || image.prompt?.text || ''}
                    className="w-full h-auto transition-transform duration-300 group-hover:scale-105"
                    loading="lazy"
                  />
                  
                  {/* Overlay */}
                  <div className="absolute inset-0 bg-gradient-to-t from-black/80 via-transparent to-transparent opacity-0 group-hover:opacity-100 transition-opacity">
                    <div className="absolute bottom-4 left-4 right-4">
                      <p className="text-sm text-white/80 line-clamp-2">
                        {image.prompt_text || image.prompt?.text}
                      </p>
                    </div>
                  </div>

                  {/* Like Badge */}
                  {image.liked && (
                    <div className="absolute top-4 right-4 bg-red-500 rounded-full p-2">
                      <Heart size={16} fill="white" className="text-white" />
                    </div>
                  )}
                </div>
              </div>
            ))}
          </Masonry>
        )}
      </main>

      {/* Lightbox */}
      {selectedImage && (
        <div
          className="fixed inset-0 bg-background/95 z-50 flex items-center justify-center p-4"
          onClick={() => setSelectedImage(null)}
        >
          <button
            onClick={() => setSelectedImage(null)}
            className="absolute top-6 right-6 p-2 rounded-full border hover:bg-secondary transition"
          >
            <X size={24} />
          </button>

          <div
            className="max-w-5xl w-full flex flex-col gap-6"
            onClick={(e) => e.stopPropagation()}
          >
            <img
              src={selectedImage.url}
              alt={selectedImage.prompt_text || selectedImage.prompt?.text || ''}
              className="w-full h-auto max-h-[70vh] object-contain rounded-lg"
            />

            <div className="flex items-start justify-between gap-6">
              <div className="flex-1">
                <p className="mb-2 opacity-80">{selectedImage.prompt_text || selectedImage.prompt?.text}</p>
                <p className="text-sm text-muted-foreground">
                  {new Date(selectedImage.created_at).toLocaleDateString()}
                </p>
              </div>

              <div className="flex gap-3">
                <button
                  onClick={() => handleLike(selectedImage.id)}
                  className={`px-6 py-3 rounded-full transition ${
                    selectedImage.liked
                      ? 'bg-red-500 hover:bg-red-600 text-white'
                      : 'border hover:bg-secondary'
                  }`}
                >
                  <Heart
                    size={20}
                    fill={selectedImage.liked ? 'white' : 'none'}
                  />
                </button>
                
                <button
                  onClick={() => handleDislike(selectedImage.id)}
                  className="px-6 py-3 rounded-full border hover:bg-secondary transition"
                >
                  Dislike
                </button>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Generate Dialog */}
      <GenerateDialog
        open={showGenerateDialog}
        onOpenChange={setShowGenerateDialog}
        onComplete={refetch}
      />
    </div>
  );
}
