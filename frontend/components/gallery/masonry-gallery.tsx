'use client'

import { motion } from 'framer-motion'
import Masonry from 'react-masonry-css'
import type { Generation } from '@/types'
import Image from 'next/image'

interface MasonryGalleryProps {
  images: Generation[]
  onImageClick: (generation: Generation) => void
}

export function MasonryGallery({ images, onImageClick }: MasonryGalleryProps) {
  const breakpointColumns = {
    default: 4,
    1536: 4,
    1280: 3,
    1024: 3,
    768: 2,
    640: 1,
  }

  return (
    <Masonry
      breakpointCols={breakpointColumns}
      className="flex w-auto gap-4"
      columnClassName="bg-clip-padding"
    >
      {images.map((generation, index) => (
        <motion.div
          key={generation.id}
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.4, delay: index * 0.05 }}
          className="mb-4 cursor-pointer group"
          onClick={() => onImageClick(generation)}
        >
          <div className="relative overflow-hidden rounded-lg bg-muted">
            <Image
              src={generation.url}
              alt={generation.prompt?.text || 'Generated image'}
              width={generation.width || 1024}
              height={generation.height || 1024}
              className="w-full h-auto object-cover transition-transform duration-300 group-hover:scale-105"
            />
            <div className="absolute inset-0 bg-black/0 group-hover:bg-black/10 transition-colors duration-300" />
          </div>
        </motion.div>
      ))}
    </Masonry>
  )
}
