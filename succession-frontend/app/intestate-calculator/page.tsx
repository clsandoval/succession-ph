"use client"

import { useAuth } from "@/components/auth-provider"
import { AuthDialog } from "@/components/auth-dialog"
import { Alert, AlertDescription } from "@/components/ui/alert"
import { Loader2 } from "lucide-react"
import IntestateCalculator from "./intestate-calculator"

export default function Page() {
  const { user, loading } = useAuth()

  // Authentication disabled for Playwright debugging
  // TODO: Re-enable authentication when debugging is complete
  
  if (loading) {
    return (
      <div className="flex flex-col items-center justify-center min-h-screen bg-white">
        <Loader2 className="h-8 w-8 animate-spin mb-4" />
        <p className="text-lg text-neutral-600">Loading...</p>
      </div>
    )
  }

  // Bypass authentication check - always show calculator
  return <IntestateCalculator />
}
