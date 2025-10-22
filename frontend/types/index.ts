export interface User {
  id: string
  email: string
  name?: string
  created_at: string
}

export interface Portfolio {
  id: string
  user_id: string
  title: string
  created_at: string
}

export interface Image {
  id: string
  portfolio_id: string
  url_original: string
  url_preview: string
  width?: number
  height?: number
  created_at: string
}

export interface ImageDescriptor {
  id: string
  image_id: string
  garment_type?: string
  silhouette?: string
  fit?: string
  neckline?: string
  sleeve_length?: string
  fabric?: string
  finish?: string
  texture?: string
  color_palette?: string[]
  pattern?: string
  embellishments?: string[]
  lighting?: any
  camera?: any
  background?: string
  pose?: string
  raw_json?: any
  created_at: string
}

export interface StyleLabel {
  name: string
  score: number
}

export interface StyleCluster {
  name: string
  weight: number
  signature: string[]
}

export interface StyleProfile {
  id: string
  user_id: string
  clusters: StyleCluster[]
  summary_text?: string
  style_labels?: StyleLabel[]
  garment_distribution?: Record<string, number>
  color_distribution?: Record<string, number>
  fabric_distribution?: Record<string, number>
  updated_at: string
  version: number
}

export interface Prompt {
  id: string
  user_id: string
  image_id?: string
  text: string
  json_spec?: any
  weights?: Record<string, number>
  created_at: string
  score?: number
}

export interface Generation {
  id: string
  user_id: string
  prompt_id: string
  provider: string
  params: any
  url: string
  url_upscaled?: string
  width?: number
  height?: number
  seed?: number
  cost_cents?: number
  created_at: string
  prompt?: Prompt
}

export type FeedbackType = 'like' | 'dislike' | 'swipe_left' | 'swipe_right'

export interface Feedback {
  id: string
  user_id: string
  generation_id: string
  type: FeedbackType
  note?: string
  created_at: string
}

export type JobStatus = 'pending' | 'processing' | 'completed' | 'failed'

export interface Job {
  id: string
  user_id: string
  type: string
  status: JobStatus
  progress: number
  error?: string
  metadata?: any
  created_at: string
  updated_at: string
}

export type GenerationMode = 'exploratory' | 'targeted'

export interface GenerationParams {
  mode: GenerationMode
  constraints?: any
  count?: number
  width?: number
  height?: number
}

export interface GalleryFilters {
  garment_type?: string
  color?: string
  fabric?: string
  cluster?: string
  liked_only?: boolean
  limit?: number
  offset?: number
}
