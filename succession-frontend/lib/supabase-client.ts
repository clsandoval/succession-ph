"use client"

import { createClient } from "@supabase/supabase-js"

const supabaseUrl = "https://lkjwyqpbqeyruvraaejn.supabase.co"
const supabaseAnonKey = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Imxrand5cXBicWV5cnV2cmFhZWpuIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTE2MDQ5NjYsImV4cCI6MjA2NzE4MDk2Nn0.0zLL4ir6ybQx-plD1HmM4j76WO-OOtcm67DfbCWP7nM"

if (!supabaseUrl) {
  throw new Error("Missing NEXT_PUBLIC_SUPABASE_URL environment variable")
}

if (!supabaseAnonKey) {
  throw new Error("Missing NEXT_PUBLIC_SUPABASE_ANON_KEY environment variable")
}

export const supabase = createClient(supabaseUrl, supabaseAnonKey, {
  auth: {
    autoRefreshToken: true,
    persistSession: true,
    detectSessionInUrl: true,
  },
})
