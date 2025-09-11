"use client"

import { useEffect } from "react"
import { useRouter } from "next/navigation"
import { supabase } from "@/lib/supabase-client"
import { Loader2 } from "lucide-react"

export default function AuthCallback() {
  const router = useRouter()

  useEffect(() => {
    const handleAuthCallback = async () => {
      const { data, error } = await supabase.auth.getSession()

      if (error) {
        console.error("Error during auth callback:", error)
        router.push("/?error=auth_error")
        return
      }

      if (data.session) {
        router.push("/")
      } else {
        router.push("/?error=no_session")
      }
    }

    handleAuthCallback()
  }, [router])

  return (
    <div className="flex flex-col items-center justify-center min-h-screen bg-white">
      <Loader2 className="h-8 w-8 animate-spin mb-4" />
      <p className="text-lg text-neutral-600">Completing sign in...</p>
    </div>
  )
}
