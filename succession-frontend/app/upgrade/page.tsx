"use client"

import { useState } from "react"
import Link from "next/link"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Alert, AlertDescription } from "@/components/ui/alert"
import { ArrowLeft, Crown, Check, Zap, FileText, Shield, Clock, Users, CreditCard, Loader2 } from "lucide-react"
import { useAuth } from "@/components/auth-provider"

const features = [
  {
    icon: FileText,
    title: "Will Validation",
    description: "AI-powered validation of wills and testamentary documents",
  },
  {
    icon: Shield,
    title: "Legal Compliance Check",
    description: "Ensure your documents meet Philippine legal requirements",
  },
  {
    icon: Clock,
    title: "Priority Support",
    description: "Get faster response times and dedicated assistance",
  },
  {
    icon: Users,
    title: "Multiple Estates",
    description: "Manage unlimited estate calculations and save results",
  },
  {
    icon: Zap,
    title: "Advanced Features",
    description: "Access to premium calculators and legal tools",
  },
]

export default function UpgradePage() {
  const { user } = useAuth()
  const [loading, setLoading] = useState(false)
  const [selectedPlan, setSelectedPlan] = useState<"monthly" | "yearly">("yearly")

  const handleUpgrade = async () => {
    try {
      setLoading(true)
      const res = await fetch("https://succession-tool.fly.dev/create-checkout-session", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ plan: selectedPlan }),
      })
      const data = await res.json()
      if (!res.ok) throw new Error(data?.error || "Failed to create checkout session")
      window.location.assign(data.checkoutUrl)
    } catch (e: any) {
      alert(e.message || "Payment initialization failed")
    } finally {
      setLoading(false)
    }
  }

  if (!user) {
    return (
      <div className="max-w-4xl mx-auto p-4 space-y-8">
        <div className="text-center">
          <Link href="/" passHref>
            <Button variant="ghost" size="icon" className="absolute top-4 left-4">
              <ArrowLeft className="h-6 w-6" />
            </Button>
          </Link>
          <Alert>
            <AlertDescription>Please sign in to upgrade your account.</AlertDescription>
          </Alert>
        </div>
      </div>
    )
  }

  return (
    <div className="max-w-4xl mx-auto p-4 space-y-8">
      <div className="text-center relative">
        <Link href="/" passHref>
          <Button variant="ghost" size="icon" className="absolute top-0 left-0">
            <ArrowLeft className="h-6 w-6" />
          </Button>
        </Link>
        <div className="flex items-center justify-center gap-2 mb-4">
          <Crown className="h-8 w-8 text-yellow-500" />
          <h1 className="text-3xl font-bold">Succession+</h1>
        </div>
        <p className="text-muted-foreground">Unlock premium features for professional estate planning</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        {/* Features */}
        <div className="space-y-6">
          <h2 className="text-2xl font-semibold">What's included</h2>
          <div className="space-y-4">
            {features.map((feature, index) => (
              <div key={index} className="flex items-start gap-3">
                <div className="bg-primary/10 p-2 rounded-lg">
                  <feature.icon className="h-5 w-5 text-primary" />
                </div>
                <div>
                  <h3 className="font-medium">{feature.title}</h3>
                  <p className="text-sm text-muted-foreground">{feature.description}</p>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Pricing */}
        <div className="space-y-6">
          <div className="flex items-center justify-center gap-4">
            <Button
              variant={selectedPlan === "monthly" ? "default" : "outline"}
              onClick={() => setSelectedPlan("monthly")}
              size="sm"
            >
              Monthly
            </Button>
            <Button
              variant={selectedPlan === "yearly" ? "default" : "outline"}
              onClick={() => setSelectedPlan("yearly")}
              size="sm"
            >
              Yearly
              <Badge variant="secondary" className="ml-2">
                Save 20%
              </Badge>
            </Button>
          </div>

          <Card className="border-2 border-primary">
            <CardHeader className="text-center">
              <CardTitle className="flex items-center justify-center gap-2">
                <Crown className="h-5 w-5 text-yellow-500" />
                Succession+
              </CardTitle>
              <div className="space-y-2">
                <div className="text-3xl font-bold">
                  ₱{selectedPlan === "monthly" ? "999" : "9,999"}
                  <span className="text-lg font-normal text-muted-foreground">
                    /{selectedPlan === "monthly" ? "month" : "year"}
                  </span>
                </div>
                {selectedPlan === "yearly" && (
                  <p className="text-sm text-green-600">Save ₱2,389 compared to monthly billing</p>
                )}
              </div>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="space-y-2">
                <div className="flex items-center gap-2">
                  <Check className="h-4 w-4 text-green-500" />
                  <span className="text-sm">Everything in Free</span>
                </div>
                {features.map((feature, index) => (
                  <div key={index} className="flex items-center gap-2">
                    <Check className="h-4 w-4 text-green-500" />
                    <span className="text-sm">{feature.title}</span>
                  </div>
                ))}
              </div>

              <Button className="w-full" size="lg" onClick={handleUpgrade} disabled={loading}>
                {loading ? (
                  <>
                    <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                    Redirecting…
                  </>
                ) : (
                  <>
                    <CreditCard className="mr-2 h-4 w-4" />
                    Upgrade Now
                  </>
                )}
              </Button>

              <p className="text-xs text-center text-muted-foreground">Cancel anytime. No hidden fees.</p>
            </CardContent>
          </Card>

          <div className="text-center space-y-2">
            <p className="text-sm text-muted-foreground">Trusted by legal professionals across the Philippines</p>
            <div className="flex items-center justify-center gap-2 text-xs text-muted-foreground">
              <Shield className="h-3 w-3" />
              <span>Secure payment processing</span>
            </div>
          </div>
        </div>
      </div>

      <div className="border-t pt-8">
        <div className="text-center space-y-4">
          <h3 className="text-lg font-semibold">Frequently Asked Questions</h3>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-left">
            <div className="space-y-2">
              <h4 className="font-medium">Can I cancel anytime?</h4>
              <p className="text-sm text-muted-foreground">
                Yes, you can cancel your subscription at any time. You'll continue to have access until the end of your
                billing period.
              </p>
            </div>
            <div className="space-y-2">
              <h4 className="font-medium">Is my data secure?</h4>
              <p className="text-sm text-muted-foreground">
                Absolutely. We use bank-level encryption and never store sensitive financial information.
              </p>
            </div>
            <div className="space-y-2">
              <h4 className="font-medium">Do you offer refunds?</h4>
              <p className="text-sm text-muted-foreground">
                We offer a 30-day money-back guarantee if you're not satisfied with Succession+.
              </p>
            </div>
            <div className="space-y-2">
              <h4 className="font-medium">Need help?</h4>
              <p className="text-sm text-muted-foreground">
                Contact our support team at support@successionph.com for any questions.
              </p>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
