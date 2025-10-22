'use client'

import { useState, useCallback } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { ChevronRight, ChevronLeft, Upload, Sparkles, Check } from 'lucide-react'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { useRouter } from 'next/navigation'
import { useDropzone } from 'react-dropzone'
import { api } from '@/lib/api'

export default function OnboardingPage() {
  const router = useRouter()
  const [step, setStep] = useState(1)
  const [formData, setFormData] = useState({
    // Step 1
    name: '',
    email: '',
    role: '',
    company: '',
    
    // Step 2
    favorite_brands: [] as string[],
    style_descriptors: [] as string[],
    color_preferences: [] as string[],
    silhouettes: [] as string[],
    occasions: [] as string[],
    
    // Step 3
    primary_goal: '',
    secondary_goals: [] as string[],
    generation_frequency: '',
    team_size: '',
    
    // Step 4
    preferred_aspect_ratios: [] as string[],
    output_styles: [] as string[],
    detail_level: '',
    experimentation_level: '',
  })

  const totalSteps = 3
  const [uploading, setUploading] = useState(false)
  const [uploadComplete, setUploadComplete] = useState(false)

  const handleNext = async () => {
    try {
      if (step === 2 && !uploadComplete) {
        // Don't advance until upload is complete
        return
      }
      if (step === totalSteps) {
        router.push('/gallery')
        return
      }
      setStep(step + 1)
    } catch (error) {
      console.error('Onboarding step failed:', error)
    }
  }

  const handleUploadComplete = () => {
    setUploadComplete(true)
    setUploading(false)
  }

  const handleBack = () => {
    setStep(Math.max(1, step - 1))
  }

  const toggleArrayItem = (field: keyof typeof formData, value: string) => {
    const current = formData[field] as string[]
    const updated = current.includes(value)
      ? current.filter(v => v !== value)
      : [...current, value]
    setFormData({ ...formData, [field]: updated })
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-background via-secondary/20 to-background flex items-center justify-center p-4">
      <div className="w-full max-w-2xl">
        {/* Progress Bar */}
        <div className="mb-8">
          <div className="flex justify-between items-center mb-2">
            <span className="text-sm text-muted-foreground">
              Step {step} of {totalSteps}
            </span>
            <span className="text-sm text-muted-foreground">
              {Math.round((step / totalSteps) * 100)}% complete
            </span>
          </div>
          <div className="h-2 bg-secondary rounded-full overflow-hidden">
            <motion.div
              className="h-full bg-primary"
              initial={{ width: 0 }}
              animate={{ width: `${(step / totalSteps) * 100}%` }}
              transition={{ duration: 0.3 }}
            />
          </div>
        </div>

        {/* Step Content */}
        <AnimatePresence mode="wait">
          <motion.div
            key={step}
            initial={{ opacity: 0, x: 20 }}
            animate={{ opacity: 1, x: 0 }}
            exit={{ opacity: 0, x: -20 }}
            transition={{ duration: 0.3 }}
            className="bg-card rounded-2xl shadow-xl p-8"
          >
            {step === 1 && <Step1 formData={formData} setFormData={setFormData} />}
            {step === 2 && (
              <Step2Upload
                uploading={uploading}
                setUploading={setUploading}
                onComplete={handleUploadComplete}
              />
            )}
            {step === 3 && <Step3Final router={router} />}
          </motion.div>
        </AnimatePresence>

        {/* Navigation */}
        <div className="flex justify-between mt-6">
          <Button
            variant="outline"
            onClick={handleBack}
            disabled={step === 1}
          >
            <ChevronLeft className="h-4 w-4 mr-2" />
            Back
          </Button>

          {step < totalSteps && (
            <Button onClick={handleNext} disabled={step === 2 && !uploadComplete}>
              Next
              <ChevronRight className="h-4 w-4 ml-2" />
            </Button>
          )}
        </div>
      </div>
    </div>
  )
}

// Step 1: Basic Info
function Step1({ formData, setFormData }: any) {
  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-3xl font-bold mb-2">Welcome to Podna</h2>
        <p className="text-muted-foreground">
          Your AI design partner that learns your unique aesthetic. Let's get started!
        </p>
      </div>

      <div className="space-y-4">
        <div>
          <Label htmlFor="name">Your Name *</Label>
          <Input
            id="name"
            value={formData.name}
            onChange={(e) => setFormData({ ...formData, name: e.target.value })}
            placeholder="Jane Doe"
            required
          />
        </div>

        <div>
          <Label htmlFor="email">Email *</Label>
          <Input
            id="email"
            type="email"
            value={formData.email}
            onChange={(e) => setFormData({ ...formData, email: e.target.value })}
            placeholder="jane@example.com"
            required
          />
        </div>

        <div>
          <Label htmlFor="role">Your Role *</Label>
          <select
            id="role"
            className="w-full p-2 border rounded-md"
            value={formData.role}
            onChange={(e) => setFormData({ ...formData, role: e.target.value })}
          >
            <option value="">Select your role</option>
            <option value="designer">Designer</option>
            <option value="creative_director">Creative Director</option>
            <option value="brand_manager">Brand Manager</option>
            <option value="student">Student</option>
            <option value="other">Other</option>
          </select>
        </div>

        <div>
          <Label htmlFor="company">Company (Optional)</Label>
          <Input
            id="company"
            value={formData.company}
            onChange={(e) => setFormData({ ...formData, company: e.target.value })}
            placeholder="Your company or studio"
          />
        </div>
      </div>
    </div>
  )
}

// Step 2: Upload Portfolio
function Step2Upload({ uploading, setUploading, onComplete }: any) {
  const [uploadedFiles, setUploadedFiles] = useState<File[]>([])
  const onDrop = useCallback((acceptedFiles: File[]) => {
    setUploadedFiles(acceptedFiles)
  }, [])

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: { 'application/zip': ['.zip'], 'image/*': ['.jpg', '.jpeg', '.png', '.webp'] },
    multiple: true,
  })

  const handleUpload = async () => {
    if (uploadedFiles.length === 0) return
    setUploading(true)
    try {
      // Mock upload delay
      await new Promise((resolve) => setTimeout(resolve, 2000))
      onComplete()
    } catch (error) {
      console.error('Upload failed:', error)
      setUploading(false)
    }
  }

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-3xl font-bold mb-2">Upload Your Portfolio</h2>
        <p className="text-muted-foreground">
          Upload images or a ZIP file that represent your aesthetic (20+ recommended).
        </p>
      </div>

      <div
        {...getRootProps()}
        className={`border-2 border-dashed rounded-lg p-12 text-center cursor-pointer transition-colors ${
          isDragActive ? 'border-primary bg-primary/5' : 'border-border hover:border-primary/50'
        }`}
      >
        <input {...getInputProps()} />
        <Upload className="h-12 w-12 mx-auto mb-4 text-muted-foreground" />
        <p className="text-lg font-medium mb-2">
          {uploadedFiles.length > 0
            ? `${uploadedFiles.length} file(s) selected`
            : 'Drop images or ZIP here'}
        </p>
        <p className="text-sm text-muted-foreground">or click to browse</p>
      </div>

      {uploadedFiles.length > 0 && !uploading && (
        <Button onClick={handleUpload} className="w-full" size="lg">
          Upload {uploadedFiles.length} file(s)
        </Button>
      )}

      {uploading && (
        <div className="flex items-center justify-center gap-3 py-4">
          <div className="animate-spin rounded-full h-6 w-6 border-2 border-border border-t-primary"></div>
          <p className="text-sm text-muted-foreground">Processing your portfolio...</p>
        </div>
      )}

      <div className="bg-secondary/50 rounded-lg p-4">
        <h3 className="font-medium text-sm mb-2">Tips for best results:</h3>
        <ul className="text-xs space-y-1 text-muted-foreground">
          <li>• Upload 20+ images for better style learning</li>
          <li>• Include a variety of garments, colors, and styles</li>
          <li>• High-quality images work best</li>
        </ul>
      </div>
    </div>
  )
}

// Step 3: Ready to Start
function Step3Final({ router }: any) {
  return (
    <div className="space-y-6 text-center">
      <div className="flex justify-center">
        <div className="h-16 w-16 rounded-full bg-primary/10 flex items-center justify-center">
          <Check className="h-8 w-8 text-primary" />
        </div>
      </div>

      <div>
        <h2 className="text-3xl font-bold mb-2">You're All Set!</h2>
        <p className="text-muted-foreground">
          Your portfolio is processing. Start generating images tailored to your aesthetic.
        </p>
      </div>

      <div className="bg-secondary/50 rounded-lg p-6 space-y-3 text-left">
        <div className="flex items-start gap-3">
          <Sparkles className="h-5 w-5 text-primary mt-0.5 flex-shrink-0" />
          <div>
            <h3 className="font-medium text-sm">Exploratory Mode</h3>
            <p className="text-xs text-muted-foreground">
              Generate diverse variations based on your profile
            </p>
          </div>
        </div>
        <div className="flex items-start gap-3">
          <Sparkles className="h-5 w-5 text-primary mt-0.5 flex-shrink-0" />
          <div>
            <h3 className="font-medium text-sm">Targeted Mode</h3>
            <p className="text-xs text-muted-foreground">
              Describe exactly what you want to create
            </p>
          </div>
        </div>
        <div className="flex items-start gap-3">
          <Sparkles className="h-5 w-5 text-primary mt-0.5 flex-shrink-0" />
          <div>
            <h3 className="font-medium text-sm">Smart Feedback</h3>
            <p className="text-xs text-muted-foreground">
              Like, dislike, or critique to refine results
            </p>
          </div>
        </div>
      </div>

      <Button size="lg" onClick={() => router.push('/gallery')} className="w-full">
        Go to Gallery
        <ChevronRight className="h-5 w-5 ml-2" />
      </Button>
    </div>
  )
}

// Reusable Toggle Chip Component
function ToggleChip({ label, selected, onToggle }: any) {
  return (
    <button
      className={`p-2 rounded-md text-sm transition-colors ${
        selected
          ? 'bg-primary text-primary-foreground'
          : 'bg-secondary hover:bg-secondary/80'
      }`}
      onClick={onToggle}
    >
      {label}
    </button>
  )
}
