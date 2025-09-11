"use client"

import { useEffect, useState } from "react"
import Link from "next/link"
import { Button } from "@/components/ui/button"
import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert"
import { CheckCircle2, ArrowLeft } from "lucide-react"

export default function UpgradeSuccessPage() {
    const [status, setStatus] = useState<"loading" | "ok" | "error">("loading")
    const [message, setMessage] = useState<string>("Confirming your payment…")

    useEffect(() => {
        const params = new URLSearchParams(window.location.search)
        const sessionId = params.get("session_id")
        if (!sessionId) {
            setStatus("error")
            setMessage("Missing session_id in the URL.")
            return
        }
        ; (async () => {
            try {
                const res = await fetch(`https://succession-tool.fly.dev/checkout-session?sessionId=${sessionId}`)
                const data = await res.json()
                if (!res.ok) throw new Error(data?.error || "Failed to retrieve session")
                if (data.payment_status === "paid" || data.status === "paid") {
                    setStatus("ok")
                    setMessage("Your upgrade to Succession+ was successful.")
                } else {
                    setStatus("error")
                    setMessage("Payment not completed. If you were charged, please contact support.")
                }
            } catch (e: any) {
                setStatus("error")
                setMessage(e.message || "Could not confirm payment.")
            }
        })()
    }, [])

    return (
        <div className="max-w-xl mx-auto p-6 space-y-6">
            <Link href="/upgrade">
                <Button variant="ghost" size="sm" className="-ml-2">
                    <ArrowLeft className="h-4 w-4 mr-1" /> Back
                </Button>
            </Link>
            {status === "ok" ? (
                <Alert>
                    <CheckCircle2 className="h-4 w-4" />
                    <AlertTitle>Payment confirmed</AlertTitle>
                    <AlertDescription>{message}</AlertDescription>
                </Alert>
            ) : (
                <Alert variant={status === "loading" ? "default" : "destructive"}>
                    <AlertTitle>{status === "loading" ? "Confirming…" : "Payment issue"}</AlertTitle>
                    <AlertDescription>{message}</AlertDescription>
                </Alert>
            )}
            <Link href="/intestate-calculator">
                <Button className="mt-2">Go to Calculator</Button>
            </Link>
        </div>
    )
} 