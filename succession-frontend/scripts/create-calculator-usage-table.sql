-- Create calculator_usage table to track each calculation
CREATE TABLE IF NOT EXISTS calculator_usage (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    user_email VARCHAR(255) NOT NULL,
    calculation_type VARCHAR(50) DEFAULT 'intestate' NOT NULL,
    net_estate DECIMAL(15,2) NOT NULL,
    heirs_count INTEGER NOT NULL,
    heirs_data JSONB NOT NULL, -- Store the complete heirs array
    calculation_results JSONB, -- Store the API response results
    applied_combination JSONB, -- Store the applied combination info
    credits_used INTEGER DEFAULT 1 NOT NULL,
    calculation_successful BOOLEAN DEFAULT true NOT NULL,
    error_message TEXT, -- Store error if calculation failed
    ip_address INET, -- Optional: track IP for analytics
    user_agent TEXT, -- Optional: track browser info
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create indexes for better query performance
CREATE INDEX IF NOT EXISTS idx_calculator_usage_user_email ON calculator_usage(user_email);
CREATE INDEX IF NOT EXISTS idx_calculator_usage_created_at ON calculator_usage(created_at);
CREATE INDEX IF NOT EXISTS idx_calculator_usage_calculation_type ON calculator_usage(calculation_type);
CREATE INDEX IF NOT EXISTS idx_calculator_usage_successful ON calculator_usage(calculation_successful);

-- Create a composite index for user history queries
CREATE INDEX IF NOT EXISTS idx_calculator_usage_user_date ON calculator_usage(user_email, created_at DESC);

-- Add comments for documentation
COMMENT ON TABLE calculator_usage IS 'Tracks each use of the inheritance calculator with user inputs and results';
COMMENT ON COLUMN calculator_usage.heirs_data IS 'JSON array containing all heir information (name, relation, degree, blood)';
COMMENT ON COLUMN calculator_usage.calculation_results IS 'JSON object containing shares, percentages, and totals from API response';
COMMENT ON COLUMN calculator_usage.applied_combination IS 'JSON object containing the legal combination applied and articles referenced';
