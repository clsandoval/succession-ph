"use client"

import { useState, useEffect, useMemo } from "react"
import type { Heir, ApiResponse, ApiError, CalculationResult, HeirRelation, AppliedCombination } from "./types"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Label } from "@/components/ui/label"
import Link from "next/link"
import { Input } from "@/components/ui/input"
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select"
import { Button } from "@/components/ui/button"
import { Checkbox } from "@/components/ui/checkbox"
import {
  PlusCircle,
  Trash,
  Loader2,
  Dices,
  ServerCrash,
  PieChartIcon,
  Scale,
  ArrowLeft,
  ChevronDown,
  Coins,
  Crown,
} from "lucide-react"
import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert"
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow, TableFooter } from "@/components/ui/table"
import { Badge } from "@/components/ui/badge"
import { PieChart, Pie, Cell } from "recharts"
import { ChartContainer } from "@/components/ui/chart"
import { Collapsible, CollapsibleContent, CollapsibleTrigger } from "@/components/ui/collapsible"
import { useAuth } from "@/components/auth-provider"

const relationOptions = [
  { value: "legitimate_child", label: "Legitimate Child" },
  { value: "illegitimate_child", label: "Illegitimate Child" },
  { value: "ascendant", label: "Ascendant (Parent/Grandparent)" },
  { value: "illegitimate_parent", label: "Illegitimate Parent" },
  { value: "spouse", label: "Spouse" },
  { value: "collateral", label: "Collateral (Sibling, Cousin, etc.)" },
  { value: "illegitimate_sibling", label: "Illegitimate Sibling" },
]

const bloodOptions = [
  { value: "na", label: "N/A" },
  { value: "full", label: "Full-Blood" },
  { value: "half", label: "Half-Blood" },
]

// Degree options for different relations
const getDegreeOptions = (relation: HeirRelation) => {
  switch (relation) {
    case "ascendant":
      return [
        { value: 1, label: "1st Degree (Parents)" },
        { value: 2, label: "2nd Degree (Grandparents)" },
        { value: 3, label: "3rd Degree (Great-grandparents)" },
      ]
    case "collateral":
    case "illegitimate_sibling":
      return [
        { value: 2, label: "2nd Degree (Siblings)" },
        { value: 3, label: "3rd Degree (Nephews/Nieces)" },
        { value: 4, label: "4th Degree (Cousins)" },
        { value: 5, label: "5th Degree (Second cousins)" },
      ]
    default:
      return []
  }
}

// --- Random Data Generation ---
const firstNames = ["Ana", "Ben", "Maria", "Juan", "Sofia", "Luis", "Elena", "Carlos", "Isabel", "Miguel"]
const lastNames = ["Santos", "Reyes", "Cruz", "Garcia", "Mendoza", "Lim", "Torres", "Vargas"]

const getRandomElement = <T,>(arr: T[]): T => arr[Math.floor(Math.random() * arr.length)]

const CHART_COLORS = ["#0088FE", "#00C49F", "#FFBB28", "#FF8042", "#8442ff", "#ff42e2", "#42d4ff", "#ffc842"]

export default function IntestateCalculator() {
  const { user, userProfile, refreshProfile } = useAuth()
  const [netEstate, setNetEstate] = useState<number>(1000000)
  const [heirs, setHeirs] = useState<Heir[]>([
    {
      id: 1,
      name: "Ana Santos",
      relation: "legitimate_child",
      degree: null,
      blood: "na",
      disqualified: false,
      disqualification_reason: "",
      descendants: [],
    },
    {
      id: 2,
      name: "Ben Santos",
      relation: "legitimate_child",
      degree: null,
      blood: "na",
      disqualified: false,
      disqualification_reason: "",
      descendants: [],
    },
    {
      id: 3,
      name: "Maria Santos",
      relation: "spouse",
      degree: null,
      blood: "na",
      disqualified: false,
      disqualification_reason: "",
      descendants: [],
    },
  ])
  const [results, setResults] = useState<CalculationResult | null>(null)
  const [appliedCombination, setAppliedCombination] = useState<AppliedCombination | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [isLoading, setIsLoading] = useState(false)
  const [backendStatus, setBackendStatus] = useState<"checking" | "ok" | "error">("checking")
  const [numRandomHeirs, setNumRandomHeirs] = useState(3)
  const [hoveredName, setHoveredName] = useState<string | null>(null)
  const [isGeneratorOpen, setIsGeneratorOpen] = useState(false)

  useEffect(() => {
    const checkHealth = async () => {
      try {
        const response = await fetch("https://succession-tool.fly.dev/health")
        if (response.ok) {
          setBackendStatus("ok")
        } else {
          setBackendStatus("error")
        }
      } catch (error) {
        setBackendStatus("error")
      }
    }
    checkHealth()
  }, [])

  const handleRandomize = () => {
    const newNetEstate = Math.floor(Math.random() * (5000000 - 50000 + 1) + 50000)
    setNetEstate(newNetEstate)

    const newHeirs: Heir[] = []
    const usedNames = new Set<string>()
    let hasSpouse = false

    for (let i = 0; i < numRandomHeirs; i++) {
      let name = ""
      do {
        name = `${getRandomElement(firstNames)} ${getRandomElement(lastNames)}`
      } while (usedNames.has(name))
      usedNames.add(name)

      let relation: HeirRelation
      do {
        relation = getRandomElement(relationOptions).value as HeirRelation
      } while (relation === "spouse" && hasSpouse)

      if (relation === "spouse") {
        hasSpouse = true
      }

      let degree: number | null = null
      let blood: "full" | "half" | "na" = "na"

      // Set degree based on relation
      if (relation === "ascendant") {
        degree = Math.floor(Math.random() * 3) + 1 // 1 to 3
      } else if (relation === "collateral" || relation === "illegitimate_sibling") {
        degree = Math.floor(Math.random() * 4) + 2 // 2 to 5
        if (degree === 2) {
          blood = getRandomElement(["full", "half"]) as "full" | "half"
        }
      }

      newHeirs.push({
        id: Date.now() + i,
        name,
        relation,
        degree,
        blood,
        disqualified: false,
        disqualification_reason: "",
        descendants: [],
      })
    }
    setHeirs(newHeirs)
    setResults(null)
    setError(null)
    setAppliedCombination(null)
  }

  const addHeir = () => {
    const newHeir: Heir = {
      id: Date.now(),
      name: "",
      relation: "",
      degree: null,
      blood: "na",
      disqualified: false,
      disqualification_reason: "",
      descendants: [],
    }
    setHeirs([...heirs, newHeir])
  }

  const updateHeir = (id: number, field: keyof Heir, value: any) => {
    setHeirs(
      heirs.map((heir) => {
        if (heir.id === id) {
          const updatedHeir = { ...heir, [field]: value }

          // Reset dependent fields when relation changes
          if (field === "relation") {
            if (value === "ascendant") {
              updatedHeir.degree = 1 // Default to parents
              updatedHeir.blood = "na"
            } else if (value === "collateral" || value === "illegitimate_sibling") {
              updatedHeir.degree = 2 // Default to siblings
              updatedHeir.blood = "na"
            } else {
              updatedHeir.degree = null
              updatedHeir.blood = "na"
            }
          }

          // Reset blood when degree changes for siblings
          if (field === "degree" && (heir.relation === "collateral" || heir.relation === "illegitimate_sibling")) {
            if (value !== 2) {
              updatedHeir.blood = "na"
            }
          }

          return updatedHeir
        }
        return heir
      }),
    )
  }

  const removeHeir = (id: number) => {
    setHeirs(heirs.filter((heir) => heir.id !== id))
  }

  const addDescendant = (heirId: number, parentPath: number[] = []) => {
    const newDescendant: Heir = {
      id: Date.now() + Math.random(), // Ensure unique ID
      name: "",
      relation: "legitimate_child",
      degree: null,
      blood: "na",
      disqualified: false,
      disqualification_reason: "",
      descendants: [],
    }

    const addToPath = (heirs: Heir[], path: number[], targetId: number): Heir[] => {
      return heirs.map(heir => {
        if (path.length === 0) {
          // We're at the target level
          if (heir.id === targetId) {
            return {
              ...heir,
              descendants: [...(heir.descendants || []), newDescendant]
            }
          }
          return heir
        } else {
          // We need to go deeper
          const [nextId, ...remainingPath] = path
          if (heir.id === nextId) {
            return {
              ...heir,
              descendants: addToPath(heir.descendants || [], remainingPath, targetId)
            }
          }
          return heir
        }
      })
    }

    if (parentPath.length === 0) {
      // Adding to top-level heir
      setHeirs(heirs.map(heir => {
        if (heir.id === heirId) {
          return {
            ...heir,
            descendants: [...(heir.descendants || []), newDescendant]
          }
        }
        return heir
      }))
    } else {
      // Adding to nested descendant
      setHeirs(addToPath(heirs, parentPath, heirId))
    }
  }

  const updateDescendant = (targetId: number, parentPath: number[], field: keyof Heir, value: any) => {
    const updateInPath = (heirs: Heir[], path: number[], targetId: number): Heir[] => {
      return heirs.map(heir => {
        if (path.length === 0) {
          // We're at the target level
          if (heir.id === targetId) {
            return { ...heir, [field]: value }
          }
          return heir
        } else {
          // We need to go deeper
          const [nextId, ...remainingPath] = path
          if (heir.id === nextId) {
            return {
              ...heir,
              descendants: updateInPath(heir.descendants || [], remainingPath, targetId)
            }
          }
          return heir
        }
      })
    }

    if (parentPath.length === 0) {
      // Updating top-level heir
      setHeirs(heirs.map(heir => {
        if (heir.id === targetId) {
          return { ...heir, [field]: value }
        }
        return heir
      }))
    } else {
      // Updating nested descendant  
      setHeirs(updateInPath(heirs, parentPath, targetId))
    }
  }

  const removeDescendant = (targetId: number, parentPath: number[]) => {
    const removeFromPath = (heirs: Heir[], path: number[], targetId: number): Heir[] => {
      if (path.length === 0) {
        // We're at the parent level, remove the target
        return heirs.filter(heir => heir.id !== targetId)
      } else {
        // We need to go deeper
        const [nextId, ...remainingPath] = path
        return heirs.map(heir => {
          if (heir.id === nextId) {
            return {
              ...heir,
              descendants: removeFromPath(heir.descendants || [], remainingPath, targetId)
            }
          }
          return heir
        })
      }
    }

    if (parentPath.length === 0) {
      // Removing from top-level heirs
      setHeirs(heirs.filter(heir => heir.id !== targetId))
    } else {
      // Removing from nested descendants
      setHeirs(removeFromPath(heirs, parentPath, targetId))
    }
  }

  // Currency input formatting for Net Estate
  const [isNetEstateFocused, setIsNetEstateFocused] = useState(false)
  const formatNumber = (n: number) => new Intl.NumberFormat("en-PH").format(n)

  const handleSubmit = async () => {
    setIsLoading(true)
    setError(null)
    setResults(null)
    setAppliedCombination(null)

    const formatHeirForApi = (heir: Omit<Heir, 'id'>): any => ({
      ...heir,
      disqualified: heir.disqualified || false,
      disqualification_reason: heir.disqualification_reason || "",
      descendants: (heir.descendants || []).map(desc => formatHeirForApi({
        name: desc.name,
        relation: desc.relation,
        degree: desc.degree,
        blood: desc.blood,
        disqualified: desc.disqualified,
        disqualification_reason: desc.disqualification_reason,
        descendants: desc.descendants
      }))
    })

    const apiHeirs = heirs.map(({ id, ...heir }) => formatHeirForApi(heir))
    let calculationSuccessful = false
    let errorMessage: string | null = null
    let calculationResults: CalculationResult | null = null
    let appliedCombinationData: AppliedCombination | null = null

    try {
      const response = await fetch("https://succession-tool.fly.dev/process-intestate", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          net_estate: netEstate,
          heirs: apiHeirs,
        }),
      })

      const data: ApiResponse | ApiError = await response.json()

      if (!response.ok) {
        const errorDetails = (data as ApiError).details
        let errorMsg = (data as ApiError).error || "An unknown error occurred."
        if (Array.isArray(errorDetails)) {
          errorMsg += ` ${errorDetails.map((d) => d.msg).join(", ")}`
        }
        errorMessage = errorMsg
        throw new Error(errorMsg)
      }

      const successData = data as ApiResponse
      calculationResults = successData.results
      appliedCombinationData = successData.applied_combination
      calculationSuccessful = true

      setResults(successData.results)
      setAppliedCombination(successData.applied_combination)
    } catch (err: any) {
      errorMessage = err.message
      setError(err.message)
    } finally {
      // Track calculator usage regardless of success/failure
      if (user?.email) {
        try {
          const { supabase } = await import("@/lib/supabase-client")

          await supabase.from("calculator_usage").insert({
            user_email: user.email,
            calculation_type: "intestate",
            net_estate: netEstate,
            heirs_count: heirs.length,
            heirs_data: apiHeirs,
            calculation_results: calculationResults,
            applied_combination: appliedCombinationData,
            credits_used: 0,
            calculation_successful: calculationSuccessful,
            error_message: errorMessage,
            user_agent: navigator.userAgent,
            created_at: new Date().toISOString(),
          })
        } catch (trackingError) {
          console.error("Error tracking calculator usage:", trackingError)
          // Don't show this error to user as it's not critical
        }
      }

      setIsLoading(false)
    }
  }

  const formatCurrency = (amount: number) => {
    return new Intl.NumberFormat("en-PH", {
      style: "currency",
      currency: "PHP",
    }).format(amount)
  }

  const totalDistributed = results ? Object.values(results.shares).reduce((sum, share) => sum + share, 0) : 0

  const chartData = useMemo(() => {
    if (!results) return []
    return Object.entries(results.percentages)
      .map(([name, value]) => ({ name, value }))
      .filter((item) => item.value > 0)
  }, [results])

  const isSubscriptionPlus = userProfile?.subscription_tier !== "free"

  const needsDegree = (relation: HeirRelation) => {
    return relation === "ascendant" || relation === "collateral" || relation === "illegitimate_sibling"
  }

  const needsBlood = (relation: HeirRelation, degree: number | null) => {
    return (relation === "collateral" || relation === "illegitimate_sibling") && degree === 2
  }

  return (
    <div className="max-w-4xl mx-auto p-4 space-y-8">
      <div className="bg-white border-b border-gray-200 sticky top-0 z-10 mb-8">
        <div className="max-w-4xl mx-auto px-4 py-4">
          <div className="flex items-center justify-between">
            {/* Left side - Back button and title */}
            <div className="flex items-center gap-4">
              <Link href="/" passHref>
                <Button variant="ghost" size="icon" aria-label="Go back to homepage" className="shrink-0">
                  <ArrowLeft className="h-5 w-5" />
                </Button>
              </Link>
              <div>
                <h1 className="text-2xl font-bold text-gray-900">Intestate Succession Calculator</h1>
                <p className="text-sm text-gray-600">Calculate inheritance shares based on Philippine law</p>
              </div>
            </div>

            {/* Right side - Credits, actions, and status */}
            <div className="flex items-center gap-2">
              {/* Credits Chip */}
              {userProfile && (
                <div className="inline-flex items-center gap-1.5 rounded-full bg-amber-50 border border-amber-200 px-3 py-1.5">
                  <Coins className="h-3.5 w-3.5 text-amber-600" />
                  <span className="text-sm font-medium text-amber-800">{userProfile.credits}</span>
                  <span className="text-[11px] text-amber-700">credits</span>
                </div>
              )}

              {/* Upgrade (subtle) */}
              {userProfile && !isSubscriptionPlus && (
                <Link href="/upgrade">
                  <Button variant="ghost" size="sm" className="h-7 px-2 text-purple-700 hover:bg-purple-50">
                    <Crown className="h-3.5 w-3.5 mr-1.5" />
                    Upgrade
                  </Button>
                </Link>
              )}

              {/* Backend status: only show when not OK */}
              <div className="flex items-center">
                {backendStatus === "checking" && (
                  <Badge variant="secondary" className="h-6 rounded-full px-2 bg-gray-50 text-gray-600 border-gray-200">
                    <Loader2 className="mr-1.5 h-3 w-3 animate-spin" />
                    <span className="text-xs">Checking</span>
                  </Badge>
                )}
                {backendStatus === "error" && (
                  <Badge variant="destructive" className="h-6 rounded-full px-2 bg-red-50 text-red-700 border-red-200">
                    <ServerCrash className="mr-1.5 h-3 w-3" />
                    <span className="text-xs">Offline</span>
                  </Badge>
                )}
              </div>
            </div>
          </div>
        </div>
      </div>
      {/* Main Content Container */}
      <div className="max-w-4xl mx-auto px-4 space-y-8">
        {/* Low Credits Warning */}
        {userProfile && userProfile.credits <= 2 && userProfile.credits > 0 && (
          <Alert>
            <Coins className="h-4 w-4" />
            <AlertTitle>Low Credits</AlertTitle>
            <AlertDescription>
              You have {userProfile.credits} credit{userProfile.credits === 1 ? "" : "s"} remaining.
              <Link href="/upgrade" className="ml-1 underline">
                Upgrade to Succession+
              </Link>{" "}
              for unlimited calculations.
            </AlertDescription>
          </Alert>
        )}

        {/* No Credits Warning */}
        {userProfile && userProfile.credits === 0 && (
          <Alert variant="destructive">
            <Coins className="h-4 w-4" />
            <AlertTitle>No Credits Remaining</AlertTitle>
            <AlertDescription>
              You've used all your credits.
              <Link href="/upgrade" className="ml-1 underline">
                Upgrade to Succession+
              </Link>{" "}
              for unlimited calculations.
            </AlertDescription>
          </Alert>
        )}

        <Collapsible open={isGeneratorOpen} onOpenChange={setIsGeneratorOpen}>
          <CollapsibleTrigger asChild>
            <Card className="cursor-pointer hover:bg-muted/50 transition-colors">
              <CardHeader className="pb-3">
                <CardTitle className="flex items-center justify-between">
                  Test Case Generator
                  <ChevronDown className={`h-4 w-4 transition-transform ${isGeneratorOpen ? "rotate-180" : ""}`} />
                </CardTitle>
                <p className="text-sm text-muted-foreground">Quickly populate random estates and heirs for testing.</p>
              </CardHeader>
            </Card>
          </CollapsibleTrigger>
          <CollapsibleContent>
            <Card className="mt-2">
              <CardContent className="pt-6">
                <div className="flex items-center space-x-4">
                  <div className="flex-1">
                    <Label htmlFor="num-heirs">Number of Heirs</Label>
                    <Input
                      id="num-heirs"
                      type="number"
                      min="1"
                      max="10"
                      value={numRandomHeirs}
                      onChange={(e) => setNumRandomHeirs(Number(e.target.value))}
                      className="mt-1"
                    />
                  </div>
                  <Button onClick={handleRandomize} variant="outline" className="self-end py-6 bg-transparent">
                    <Dices className="w-5 h-5 mr-2" />
                    Randomize
                  </Button>
                </div>
              </CardContent>
            </Card>
          </CollapsibleContent>
        </Collapsible>

        <Card>
          <CardHeader>
            <CardTitle>Estate & Heirs</CardTitle>
          </CardHeader>
          <CardContent className="space-y-6">
            <div>
              <Label htmlFor="net-estate" className="text-base font-medium">
                Net Hereditary Estate
              </Label>
              <Input
                id="net-estate"
                type="text"
                placeholder="e.g., 1,000,000"
                value={isNetEstateFocused ? String(netEstate || "") : formatNumber(netEstate)}
                onChange={(e) => {
                  const digitsOnly = e.target.value.replace(/[^0-9]/g, "")
                  setNetEstate(digitsOnly ? Number(digitsOnly) : 0)
                }}
                onFocus={() => setIsNetEstateFocused(true)}
                onBlur={() => setIsNetEstateFocused(false)}
                className="mt-2 text-lg"
              />
            </div>

            <div className="space-y-4">
              <div className="flex justify-between items-center">
                <Label className="text-base font-medium">Heirs</Label>
                <Button onClick={addHeir} variant="outline" size="sm">
                  <PlusCircle className="w-4 h-4 mr-2" />
                  Add Heir
                </Button>
              </div>
              <div className="space-y-2">
                {heirs.map((heir, index) => (
                  <Card key={heir.id} className="p-4 border-muted">
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                      <Input
                        placeholder={`Heir ${index + 1} Name`}
                        value={heir.name}
                        onChange={(e) => updateHeir(heir.id, "name", e.target.value)}
                      />
                      <Select value={heir.relation} onValueChange={(value) => updateHeir(heir.id, "relation", value)}>
                        <SelectTrigger>
                          <SelectValue placeholder="Select Relation" />
                        </SelectTrigger>
                        <SelectContent>
                          {relationOptions.map((opt) => (
                            <SelectItem key={opt.value} value={opt.value}>
                              {opt.label}
                            </SelectItem>
                          ))}
                        </SelectContent>
                      </Select>

                      {/* Degree field for ascendants and collaterals */}
                      {needsDegree(heir.relation) && (
                        <Select
                          value={heir.degree?.toString() || ""}
                          onValueChange={(value) => updateHeir(heir.id, "degree", Number(value))}
                        >
                          <SelectTrigger>
                            <SelectValue placeholder="Select Degree" />
                          </SelectTrigger>
                          <SelectContent>
                            {getDegreeOptions(heir.relation).map((opt) => (
                              <SelectItem key={opt.value} value={opt.value.toString()}>
                                {opt.label}
                              </SelectItem>
                            ))}
                          </SelectContent>
                        </Select>
                      )}

                      {/* Blood field for 2nd degree collaterals/siblings */}
                      {needsBlood(heir.relation, heir.degree) && (
                        <Select value={heir.blood} onValueChange={(value) => updateHeir(heir.id, "blood", value)}>
                          <SelectTrigger>
                            <SelectValue placeholder="Select Blood Type" />
                          </SelectTrigger>
                          <SelectContent>
                            {bloodOptions.map((opt) => (
                              <SelectItem key={opt.value} value={opt.value}>
                                {opt.label}
                              </SelectItem>
                            ))}
                          </SelectContent>
                        </Select>
                      )}
                    </div>

                    {/* Disqualification Section */}
                    <div className="mt-4 pt-4 border-t border-gray-100 space-y-3">
                      <div className="flex items-center space-x-2">
                        <Checkbox
                          id={`disqualified-${heir.id}`}
                          checked={heir.disqualified || false}
                          onCheckedChange={(checked) => updateHeir(heir.id, "disqualified", checked)}
                        />
                        <Label htmlFor={`disqualified-${heir.id}`} className="text-sm">
                          Disqualified (predeceased, disinherited, etc.)
                        </Label>
                      </div>

                      {heir.disqualified && (
                        <Input
                          placeholder="Reason for disqualification"
                          value={heir.disqualification_reason || ""}
                          onChange={(e) => updateHeir(heir.id, "disqualification_reason", e.target.value)}
                          className="text-sm"
                        />
                      )}
                    </div>

                    {/* Descendants Section (Representation) */}
                    {heir.disqualified && (
                      <div className="mt-4 pt-4 border-t border-gray-100 space-y-3">
                        <div className="flex justify-between items-center">
                          <Label className="text-sm font-medium">Descendants (Representation)</Label>
                          <Button
                            onClick={() => addDescendant(heir.id)}
                            variant="outline"
                            size="sm"
                            className="h-7 px-2 text-xs"
                          >
                            <PlusCircle className="w-3 h-3 mr-1" />
                            Add Descendant
                          </Button>
                        </div>

                        {heir.descendants && heir.descendants.length > 0 && (
                          <div className="space-y-2 pl-4 border-l-2 border-gray-200">
                            {heir.descendants.map((descendant, descIndex) => (
                              <div key={descendant.id} className="bg-gray-50 p-3 rounded-md">
                                <div className="grid grid-cols-1 md:grid-cols-2 gap-2">
                                  <Input
                                    placeholder={`Descendant ${descIndex + 1} Name`}
                                    value={descendant.name}
                                    onChange={(e) => updateDescendant(descendant.id!, [heir.id], "name", e.target.value)}
                                    className="text-sm"
                                  />
                                  <Select
                                    value={descendant.relation}
                                    onValueChange={(value) => updateDescendant(descendant.id!, [heir.id], "relation", value)}
                                  >
                                    <SelectTrigger className="text-sm">
                                      <SelectValue placeholder="Select Relation" />
                                    </SelectTrigger>
                                    <SelectContent>
                                      {relationOptions.map((opt) => (
                                        <SelectItem key={opt.value} value={opt.value}>
                                          {opt.label}
                                        </SelectItem>
                                      ))}
                                    </SelectContent>
                                  </Select>
                                </div>

                                <div className="flex justify-between items-center mt-2">
                                  <div className="flex items-center space-x-2">
                                    <Checkbox
                                      id={`disqualified-descendant-${descendant.id}`}
                                      checked={descendant.disqualified || false}
                                      onCheckedChange={(checked) => updateDescendant(descendant.id!, [heir.id], "disqualified", checked)}
                                    />
                                    <Label htmlFor={`disqualified-descendant-${descendant.id}`} className="text-xs">
                                      Disqualified
                                    </Label>
                                  </div>
                                  <Button
                                    onClick={() => removeDescendant(descendant.id!, [heir.id])}
                                    variant="ghost"
                                    size="sm"
                                    className="text-red-500 hover:text-red-600 h-7 px-2 text-xs"
                                  >
                                    <Trash className="w-3 h-3 mr-1" />
                                    Remove
                                  </Button>
                                </div>

                                {/* Disqualification reason and nested descendants */}
                                {descendant.disqualified && (
                                  <div className="mt-2 space-y-2">
                                    <Input
                                      placeholder="Reason for disqualification"
                                      value={descendant.disqualification_reason || ""}
                                      onChange={(e) => updateDescendant(descendant.id!, [heir.id], "disqualification_reason", e.target.value)}
                                      className="text-xs"
                                    />
                                    <div className="flex justify-between items-center">
                                      <Label className="text-xs font-medium">Sub-descendants</Label>
                                      <Button
                                        onClick={() => addDescendant(descendant.id!, [heir.id])}
                                        variant="outline"
                                        size="sm"
                                        className="h-6 px-1 text-xs"
                                      >
                                        <PlusCircle className="w-2 h-2 mr-1" />
                                        Add
                                      </Button>
                                    </div>
                                    {descendant.descendants && descendant.descendants.length > 0 && (
                                      <div className="space-y-1 pl-3 border-l border-gray-300">
                                        {descendant.descendants.map((subDesc, subIndex) => (
                                          <div key={subDesc.id} className="bg-gray-100 p-2 rounded text-xs">
                                            <div className="grid grid-cols-2 gap-1">
                                              <Input
                                                placeholder={`Sub ${subIndex + 1} Name`}
                                                value={subDesc.name}
                                                onChange={(e) => updateDescendant(subDesc.id!, [heir.id, descendant.id!], "name", e.target.value)}
                                                className="text-xs h-7"
                                              />
                                              <Select
                                                value={subDesc.relation}
                                                onValueChange={(value) => updateDescendant(subDesc.id!, [heir.id, descendant.id!], "relation", value)}
                                              >
                                                <SelectTrigger className="text-xs h-7">
                                                  <SelectValue placeholder="Relation" />
                                                </SelectTrigger>
                                                <SelectContent>
                                                  {relationOptions.map((opt) => (
                                                    <SelectItem key={opt.value} value={opt.value}>
                                                      {opt.label}
                                                    </SelectItem>
                                                  ))}
                                                </SelectContent>
                                              </Select>
                                            </div>
                                            <div className="flex justify-end mt-1">
                                              <Button
                                                onClick={() => removeDescendant(subDesc.id!, [heir.id, descendant.id!])}
                                                variant="ghost"
                                                size="sm"
                                                className="text-red-500 hover:text-red-600 h-5 px-1 text-xs"
                                              >
                                                <Trash className="w-2 h-2" />
                                              </Button>
                                            </div>
                                          </div>
                                        ))}
                                      </div>
                                    )}
                                  </div>
                                )}
                              </div>
                            ))}
                          </div>
                        )}
                      </div>
                    )}
                    <div className="flex justify-end mt-3 border-t pt-3 opacity-70 hover:opacity-100 transition-opacity">
                      <Button
                        onClick={() => removeHeir(heir.id)}
                        variant="ghost"
                        size="sm"
                        className="text-red-500 hover:text-red-600"
                      >
                        <Trash className="w-4 h-4 mr-1" /> Remove
                      </Button>
                    </div>
                  </Card>
                ))}
              </div>
            </div>
          </CardContent>
        </Card>

        <div className="text-center">
          <Button onClick={handleSubmit} size="lg" disabled={isLoading || backendStatus !== "ok"}>
            {isLoading ? <Loader2 className="mr-2 h-4 w-4 animate-spin" /> : null}
            Calculate Shares
          </Button>
        </div>

        {error && (
          <Alert variant="destructive">
            <AlertTitle>Calculation Failed</AlertTitle>
            <AlertDescription>{error}</AlertDescription>
          </Alert>
        )}

        {results && (
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center">
                <PieChartIcon className="mr-2 h-6 w-6" />
                Calculation Results
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-8">
              <div className="grid grid-cols-1 lg:grid-cols-2 gap-8 items-start">
                <div className="overflow-x-auto">
                  <Table>
                    <TableHeader>
                      <TableRow>
                        <TableHead>Heir</TableHead>
                        <TableHead className="text-right">Share Amount</TableHead>
                        <TableHead className="text-right">Percentage</TableHead>
                      </TableRow>
                    </TableHeader>
                    <TableBody>
                      {Object.entries(results.shares).map(([name, amount]) => {
                        const isDimmed = hoveredName && hoveredName !== name
                        const colorIndex = chartData.findIndex((d) => d.name === name)

                        return (
                          <TableRow
                            key={name}
                            onMouseEnter={() => setHoveredName(name)}
                            onMouseLeave={() => setHoveredName(null)}
                            className={`transition-opacity ${isDimmed ? "opacity-40" : "opacity-100"}`}
                          >
                            <TableCell className="font-medium">
                              <div className="flex items-center">
                                <span
                                  className="w-3 h-3 rounded-full mr-3 shrink-0"
                                  style={{
                                    backgroundColor:
                                      colorIndex !== -1 ? CHART_COLORS[colorIndex % CHART_COLORS.length] : "#ccc",
                                  }}
                                />
                                {name}
                              </div>
                            </TableCell>
                            <TableCell className="text-right">{formatCurrency(amount)}</TableCell>
                            <TableCell className="text-right">{results.percentages[name].toFixed(2)}%</TableCell>
                          </TableRow>
                        )
                      })}
                    </TableBody>
                    <TableFooter>
                      <TableRow className="bg-muted/50 font-bold">
                        <TableHead>Total Distributed</TableHead>
                        <TableHead className="text-right">{formatCurrency(totalDistributed)}</TableHead>
                        <TableHead className="text-right">{results.total_percentage.toFixed(2)}%</TableHead>
                      </TableRow>
                    </TableFooter>
                  </Table>
                  {!results.calculation_valid && (
                    <Alert variant="destructive" className="mt-4">
                      <AlertTitle>Calculation Warning</AlertTitle>
                      <AlertDescription>
                        The total distributed amount does not match the net estate. This may be due to rules of legitime
                        or rounding.
                      </AlertDescription>
                    </Alert>
                  )}
                </div>
                <div className="flex flex-col items-center">
                  <ChartContainer config={{}} className="min-h-[250px] w-full">
                    <PieChart>
                      <Pie
                        data={chartData}
                        dataKey="value"
                        nameKey="name"
                        cx="50%"
                        cy="50%"
                        outerRadius={100}
                        labelLine={false}
                        onMouseEnter={(data) => setHoveredName(data.name)}
                        onMouseLeave={() => setHoveredName(null)}
                      >
                        {chartData.map((entry, index) => (
                          <Cell
                            key={`cell-${index}`}
                            fill={CHART_COLORS[index % CHART_COLORS.length]}
                            className={`transition-opacity ${hoveredName && hoveredName !== entry.name ? "opacity-40" : "opacity-100"}`}
                          />
                        ))}
                      </Pie>
                    </PieChart>
                  </ChartContainer>
                </div>
              </div>
              {appliedCombination && (
                <Alert>
                  <Scale className="h-4 w-4" />
                  <AlertTitle className="capitalize font-bold">
                    Combination #{appliedCombination.number}: {appliedCombination.description}
                  </AlertTitle>
                  <AlertDescription className="mt-2 space-y-2">
                    <div>
                      <p className="font-semibold">Distribution Rule:</p>
                      <p>{appliedCombination.distribution_rule}</p>
                    </div>
                    <div>
                      <p className="font-semibold">Applicable Articles:</p>
                      <p className="text-sm text-muted-foreground">{appliedCombination.applicable_articles}</p>
                    </div>
                  </AlertDescription>
                </Alert>
              )}
            </CardContent>
          </Card>
        )}
      </div>{" "}
      {/* End of main content container */}
    </div>
  )
}
