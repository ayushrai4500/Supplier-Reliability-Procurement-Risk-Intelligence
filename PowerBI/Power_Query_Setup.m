// ============================================================================
// Power Query M Templates for Power BI Desktop
// ============================================================================
// Instructions:
//   1. In Power BI Desktop -> Transform Data -> Manage Parameters -> New Parameter:
//        Name: ProjectRootPath
//        Type: Text
//        Current Value: C:\Users\raiay\OneDrive\Documents\Desktop\Supplier_Reliability_Procurement_Risk_Intelligence
//   2. Create Blank Queries using the scripts below for:
//        - Dim_Supplier_Risk
//        - Fact_Purchase_Orders
// ============================================================================

// --- QUERY 1: Dim_Supplier_Risk ---
let
    Source = Csv.Document(
        File.Contents(ProjectRootPath & "\Reports\supplier_risk_report.csv"),
        [Delimiter = ",", Columns = 27, Encoding = 65001, QuoteStyle = QuoteStyle.None]
    ),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    TypedColumns = Table.TransformColumnTypes(
        PromotedHeaders,
        {
            {"supplier_id", type text},
            {"supplier_name", type text},
            {"region", type text},
            {"category_specialty", type text},
            {"contract_tier", type text},
            {"total_orders", Int64.Type},
            {"delivered_orders", Int64.Type},
            {"missing_delivery_orders", Int64.Type},
            {"on_time_orders", Int64.Type},
            {"in_full_orders", Int64.Type},
            {"otif_orders", Int64.Type},
            {"on_time_rate_pct", type number},
            {"in_full_rate_pct", type number},
            {"otif_rate_pct", type number},
            {"average_delay_days", type number},
            {"total_ordered_qty", Int64.Type},
            {"total_received_qty", Int64.Type},
            {"total_shortfall_qty", Int64.Type},
            {"total_order_value", type number},
            {"otif_failure_risk", type number},
            {"late_delivery_risk", type number},
            {"incomplete_delivery_risk", type number},
            {"delay_risk", type number},
            {"risk_score", type number},
            {"risk_category", type text},
            {"action_priority", type text},
            {"risk_rank", Int64.Type}
        }
    )
in
    TypedColumns


// --- QUERY 2: Fact_Purchase_Orders ---
let
    Source = Csv.Document(
        File.Contents(ProjectRootPath & "\Data\Processed\purchase_orders_cleaned.csv"),
        [Delimiter = ",", Columns = 14, Encoding = 65001, QuoteStyle = QuoteStyle.None]
    ),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    TypedColumns = Table.TransformColumnTypes(
        PromotedHeaders,
        {
            {"po_id", type text},
            {"supplier_id", type text},
            {"order_date", type date},
            {"expected_delivery_date", type date},
            {"actual_delivery_date", type date},
            {"quantity_ordered", Int64.Type},
            {"quantity_received", Int64.Type},
            {"unit_cost", type number},
            {"order_status", type text},
            {"item_category", type text},
            {"delay_days", type number},
            {"quantity_shortfall", Int64.Type},
            {"order_value", type number},
            {"is_delivered", type logical}
        }
    )
in
    TypedColumns
