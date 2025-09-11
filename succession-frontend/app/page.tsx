"use client"

import Link from "next/link"
import { Button } from "@/components/ui/button"
import { ArrowRight, Crown, Loader2 } from "lucide-react"
import { AuthDialog } from "@/components/auth-dialog"
import { UserMenu } from "@/components/user-menu"
import { useAuth } from "@/components/auth-provider"

export default function HomePage() {
  const { user, loading } = useAuth()

  // Debug logging
  console.log("HomePage - loading:", loading, "user:", user)

  return (
    <div className="flex flex-col items-center justify-center min-h-screen bg-white text-black p-4">
      <div className="absolute top-4 right-4">
        {loading ? (
          <div className="flex items-center gap-2">
            <Loader2 className="h-4 w-4 animate-spin" />
            <span className="text-sm text-gray-500">Loading...</span>
          </div>
        ) : user ? (
          <UserMenu />
        ) : (
          <AuthDialog />
        )}
      </div>

      <main className="text-center">
        <h1 className="text-5xl md:text-7xl font-bold tracking-tight">Succession PH</h1>
        <p className="mt-4 text-lg md:text-xl text-neutral-600 max-w-2xl mx-auto">
          Calculate inheritance shares with clarity and confidence.
        </p>
        <div className="mt-8 space-y-4">
          <Link href="/intestate-calculator">
            <Button
              variant="outline"
              className="bg-transparent text-black border-black hover:bg-black hover:text-white transition-colors duration-300 h-12 px-8 text-lg"
            >
              Go to Calculator
              <ArrowRight className="ml-2 h-5 w-5" />
            </Button>
          </Link>

          <div>
            <Button
              variant="outline"
              disabled
              className="bg-transparent text-neutral-400 border-neutral-300 cursor-not-allowed h-12 px-8 text-lg"
            >
              <Crown className="mr-2 h-5 w-5" />
              Will Validation
              <span className="ml-2 text-xs bg-neutral-200 text-neutral-600 px-2 py-1 rounded">Succession+</span>
            </Button>
            <p className="text-sm text-neutral-500 mt-2">Premium feature - Coming soon</p>
          </div>
        </div>
      </main>

      <footer className="absolute bottom-4 text-neutral-400 text-sm">
        <p>&copy; {new Date().getFullYear()} Succession PH. For informational purposes only.</p>
      </footer>
    </div>
  )
}
