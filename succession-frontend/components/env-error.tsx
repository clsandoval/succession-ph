import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert"
import { AlertTriangle } from "lucide-react"

export function EnvError() {
  return (
    <div className="max-w-2xl mx-auto p-4">
      <Alert variant="destructive">
        <AlertTriangle className="h-4 w-4" />
        <AlertTitle>Configuration Error</AlertTitle>
        <AlertDescription className="mt-2 space-y-2">
          <p>
            Missing required environment variables. Please create a <code>.env.local</code> file in your project root
            with:
          </p>
          <pre className="bg-muted p-2 rounded text-sm mt-2">
            {`NEXT_PUBLIC_SUPABASE_URL=your_supabase_url
NEXT_PUBLIC_SUPABASE_ANON_KEY=your_supabase_anon_key`}
          </pre>
          <p className="text-sm">
            Get these values from your Supabase project dashboard at{" "}
            <a href="https://supabase.com/dashboard" className="underline" target="_blank" rel="noopener noreferrer">
              supabase.com/dashboard
            </a>
          </p>
        </AlertDescription>
      </Alert>
    </div>
  )
}
