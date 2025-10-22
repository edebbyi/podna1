import axios from 'axios'

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

const client = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

export const api = {
  // Upload
  async uploadZip(file: File) {
    const formData = new FormData()
    formData.append('file', file)
    const { data } = await client.post('/upload/zip', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
    return data
  },

  async getJobStatus(jobId: string) {
    const { data } = await client.get(`/upload/jobs/${jobId}`)
    return data
  },

  // Portfolio
  async getPortfolio() {
    const { data } = await client.get('/portfolio')
    return data
  },

  // Style Profile
  async getStyleProfile() {
    const { data } = await client.get('/style-profile')
    return data
  },

  async regenerateStyleProfile() {
    const { data } = await client.post('/style-profile/regenerate')
    return data
  },

  // Generation
  async generateImages(params: any) {
    const { data } = await client.post('/api/generation/generate', params)
    return data
  },

  async listGenerations(params: any = {}) {
    const { data } = await client.get('/api/generation/list', { params })
    return data
  },

  async likeGeneration(generation_id: string) {
    const { data } = await client.post('/api/feedback/like', { generation_id })
    return data
  },

  async dislikeGeneration(generation_id: string) {
    const { data } = await client.post('/api/feedback/dislike', { generation_id })
    return data
  },

  async getGeneration(id: string) {
    const { data } = await client.get(`/generate/${id}`)
    return data
  },

  // Feedback
  async submitFeedback(feedback: any) {
    const { data } = await client.post('/feedback', feedback)
    return data
  },

  async submitCritique(critique: any) {
    const { data } = await client.post('/feedback/critique', critique)
    return data
  },

  // Onboarding
  async onboardingStep1(payload: any) {
    const { data } = await client.post('/onboarding/step1', payload)
    return data
  },
  async onboardingStep2(payload: any) {
    const { data } = await client.post('/onboarding/step2', payload)
    return data
  },
  async onboardingStep3(payload: any) {
    const { data } = await client.post('/onboarding/step3', payload)
    return data
  },
  async onboardingStep4(payload: any) {
    const { data } = await client.post('/onboarding/step4', payload)
    return data
  },

  // Voice (Phase 2)
  async parseVoiceIntent(audio: Blob) {
    const formData = new FormData()
    formData.append('audio', audio)
    const { data } = await client.post('/voice/intent', formData)
    return data
  },
}
