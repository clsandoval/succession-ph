"use client"

import type React from "react"
import { createContext, useContext, useEffect, useState } from "react"
import type { User } from "@supabase/supabase-js"

// Check if environment variables are available
const supabaseUrl = "https://lkjwyqpbqeyruvraaejn.supabase.co"
const supabaseAnonKey = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Imxrand5cXBicWV5cnV2cmFhZWpuIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTE2MDQ5NjYsImV4cCI6MjA2NzE4MDk2Nn0.0zLL4ir6ybQx-plD1HmM4j76WO-OOtcm67DfbCWP7nM"

interface UserProfile {
  id: string
  email: string
  full_name: string | null
  credits: number
  subscription_tier: string
  created_at: string
  updated_at: string
}

interface AuthContextType {
  user: User | null
  userProfile: UserProfile | null
  loading: boolean
  signIn: (email: string, password: string) => Promise<void>
  signUp: (email: string, password: string) => Promise<void>
  signInWithGoogle: () => Promise<void>
  signOut: () => Promise<void>
  refreshProfile: () => Promise<void>
}

const AuthContext = createContext<AuthContextType | undefined>(undefined)

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<User | null>(null)
  const [userProfile, setUserProfile] = useState<UserProfile | null>(null)
  const [loading, setLoading] = useState(true)

  const fetchUserProfile = async (email: string) => {
    try {
      const { supabase } = await import("@/lib/supabase-client")
      const { data: profile, error } = await supabase.from("user_profiles").select("*").eq("email", email).single()

      if (error) {
        // If profile doesn't exist, create one
        if (error.code === "PGRST116") {
          const { data: newProfile, error: createError } = await supabase
            .from("user_profiles")
            .insert({
              email,
              full_name: user?.user_metadata?.full_name || user?.user_metadata?.name || null,
              credits: 10,
              subscription_tier: "free",
              created_at: new Date().toISOString(),
              updated_at: new Date().toISOString(),
            })
            .select()
            .single()

          if (!createError && newProfile) {
            setUserProfile(newProfile)
          }
        }
      } else {
        setUserProfile(profile)
      }
    } catch (error) {
      console.error("Error fetching user profile:", error)
    }
  }

  const refreshProfile = async () => {
    if (user?.email) {
      await fetchUserProfile(user.email)
    }
  }

  useEffect(() => {
    let mounted = true

    const initAuth = async () => {
      try {
        const { supabase } = await import("@/lib/supabase-client")

        // Get initial session
        const {
          data: { session },
          error,
        } = await supabase.auth.getSession()

        if (error) {
          console.error("Error getting session:", error)
        }

        if (mounted) {
          setUser(session?.user ?? null)
          if (session?.user?.email) {
            await fetchUserProfile(session.user.email)
          }
          setLoading(false)
        }

        // Listen for auth changes
        const {
          data: { subscription },
        } = supabase.auth.onAuthStateChange(async (event, session) => {
          if (mounted) {
            setUser(session?.user ?? null)

            if (session?.user?.email) {
              await fetchUserProfile(session.user.email)
            } else {
              setUserProfile(null)
            }

            setLoading(false)
          }
        })

        return () => {
          subscription.unsubscribe()
        }
      } catch (error) {
        console.error("Error initializing auth:", error)
        if (mounted) {
          setLoading(false)
        }
      }
    }

    initAuth()

    return () => {
      mounted = false
    }
  }, [])

  const signIn = async (email: string, password: string) => {
    const { supabase } = await import("@/lib/supabase-client")
    const { error } = await supabase.auth.signInWithPassword({
      email,
      password,
    })
    if (error) throw error
  }

  const signUp = async (email: string, password: string) => {
    const { supabase } = await import("@/lib/supabase-client")
    const { error } = await supabase.auth.signUp({
      email,
      password,
    })
    if (error) throw error
  }

  const signInWithGoogle = async () => {
    const { supabase } = await import("@/lib/supabase-client")
    const { error } = await supabase.auth.signInWithOAuth({
      provider: "google",
      options: {
        redirectTo: `${window.location.origin}/auth/callback`,
      },
    })
    if (error) throw error
  }

  const signOut = async () => {
    const { supabase } = await import("@/lib/supabase-client")
    const { error } = await supabase.auth.signOut()
    if (error) throw error
    setUserProfile(null)
  }

  return (
    <AuthContext.Provider
      value={{ user, userProfile, loading, signIn, signUp, signInWithGoogle, signOut, refreshProfile }}
    >
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth() {
  const context = useContext(AuthContext)
  if (context === undefined) {
    throw new Error("useAuth must be used within an AuthProvider")
  }
  return context
}
