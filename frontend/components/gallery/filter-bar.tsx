'use client'

import { Button } from '@/components/ui/button'

interface FilterBarProps {
  filters: {
    garment_type: string
    color: string
    fabric: string
    liked_only: boolean
  }
  onFilterChange: (filters: any) => void
}

export function FilterBar({ filters, onFilterChange }: FilterBarProps) {
  const garmentTypes = ['dress', 'top', 'pants', 'jacket', 'skirt', 'suit']
  const colors = ['black', 'white', 'red', 'blue', 'green', 'neutral']
  const fabrics = ['silk', 'cotton', 'denim', 'leather', 'wool', 'synthetic']

  const updateFilter = (key: string, value: string) => {
    onFilterChange({
      ...filters,
      [key]: filters[key as keyof typeof filters] === value ? '' : value,
    })
  }

  const hasActiveFilters = filters.garment_type || filters.color || filters.fabric

  return (
    <div className="border-b bg-background">
      <div className="container py-4">
        <div className="flex flex-wrap gap-4">
          {/* Garment Type */}
          <div className="flex flex-wrap gap-2 items-center">
            <span className="text-sm font-medium text-muted-foreground">Type:</span>
            {garmentTypes.map((type) => (
              <Button
                key={type}
                variant={filters.garment_type === type ? 'default' : 'outline'}
                size="sm"
                onClick={() => updateFilter('garment_type', type)}
              >
                {type}
              </Button>
            ))}
          </div>

          {/* Color */}
          <div className="flex flex-wrap gap-2 items-center">
            <span className="text-sm font-medium text-muted-foreground">Color:</span>
            {colors.map((color) => (
              <Button
                key={color}
                variant={filters.color === color ? 'default' : 'outline'}
                size="sm"
                onClick={() => updateFilter('color', color)}
              >
                {color}
              </Button>
            ))}
          </div>

          {/* Fabric */}
          <div className="flex flex-wrap gap-2 items-center">
            <span className="text-sm font-medium text-muted-foreground">Fabric:</span>
            {fabrics.map((fabric) => (
              <Button
                key={fabric}
                variant={filters.fabric === fabric ? 'default' : 'outline'}
                size="sm"
                onClick={() => updateFilter('fabric', fabric)}
              >
                {fabric}
              </Button>
            ))}
          </div>

          {/* Clear filters */}
          {hasActiveFilters && (
            <Button
              variant="ghost"
              size="sm"
              onClick={() =>
                onFilterChange({
                  garment_type: '',
                  color: '',
                  fabric: '',
                  liked_only: filters.liked_only,
                })
              }
            >
              Clear Filters
            </Button>
          )}
        </div>
      </div>
    </div>
  )
}
