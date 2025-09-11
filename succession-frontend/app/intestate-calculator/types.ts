export type HeirRelation =
  | "legitimate_child"
  | "illegitimate_child"
  | "ascendant"
  | "illegitimate_parent"
  | "spouse"
  | "collateral"
  | "illegitimate_sibling"
  | ""

export type BloodType = "full" | "half" | "na"

export interface Heir {
  id: number
  name: string
  relation: HeirRelation
  degree: number | null
  blood: BloodType
  disqualified?: boolean
  disqualification_reason?: string
  descendants?: Heir[]
}

export interface ApiHeir {
  name: string
  relation: HeirRelation
  degree: number | null
  blood: BloodType
  disqualified?: boolean
  disqualification_reason?: string
  descendants?: ApiHeir[]
}

export interface CalculationResult {
  shares: { [key: string]: number }
  percentages: { [key: string]: number }
  total_distributed: number
  total_percentage: number
  calculation_valid: boolean
}

export interface AppliedCombination {
  number: number
  description: string
  applicable_articles: string
  distribution_rule: string
}

export interface ApiResponse {
  status: "success"
  message: string
  processedAt: string
  input: {
    net_estate: number
    heirs_count: number
    heirs: ApiHeir[]
  }
  results: CalculationResult
  applied_combination: AppliedCombination
}

export interface ApiError {
  error: string
  details?: any[]
}
