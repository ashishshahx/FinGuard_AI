export interface ApiErrorDetail {
  code: string;
  message: string;
  details?: unknown;
}

export interface ApiErrorResponse {
  error: ApiErrorDetail;
}

export interface ModelMetadata {
  model_name: string;
  input_dim: number;
  hidden_dim: number;
  output_dim: number;
  heads: number;
  dropout: number;
  feature_columns: string[];
  relationship_columns: string[];
}

export interface DatasetAvailability {
  name: string;
  available: boolean;
  size_bytes: number;
  size_mb: number;
}

export interface HealthResponse {
  status: string;
  datasets_available: string[];
  datasets: DatasetAvailability[];
  model_available: boolean;
  model_loaded: boolean;
  model_path: string;
  model_error: string | null;
  model_metadata: ModelMetadata | null;
}

export interface DatasetItem {
  name: string;
  available: boolean;
  size_bytes: number;
  size_mb: number;
}

export interface DatasetListResponse {
  datasets: DatasetItem[];
}

export interface ColumnSchemaItem {
  column: string;
  dtype: string;
  missing_values: number;
  unique_values: number;
}

export interface MissingColumnItem {
  column: string;
  missing_values: number;
  missing_percentage: number;
}

export interface NumericSummaryItem {
  column: string;
  count: number;
  mean: number | null;
  std: number | null;
  min: number | null;
  p25: number | null;
  p50: number | null;
  p75: number | null;
  max: number | null;
}

export interface DatasetValidationResult {
  required_columns: string[];
  missing_required_columns: string[];
  has_required_columns: boolean;
  gat_required_features: string[];
  missing_gat_features: string[];
  has_gat_features: boolean;
  warnings: string[];
}

export interface FraudDistributionSummary {
  available: boolean;
  fraud_count?: number | null;
  non_fraud_count?: number | null;
  fraud_percentage?: number | null;
  non_fraud_percentage?: number | null;
}

export interface DatasetUploadResponse {
  file_name: string;
  file_size_mb: number;
  rows: number;
  columns: number;
  missing_values: number;
  duplicate_rows: number;
  preview: Record<string, unknown>[];
  schema_info: ColumnSchemaItem[];
  validation: DatasetValidationResult;
  fraud_distribution: FraudDistributionSummary;
  missing_analysis_top30: MissingColumnItem[];
  numeric_columns_count: number;
  categorical_columns_count: number;
  numeric_summary: NumericSummaryItem[];
  saved: boolean;
  saved_as: string | null;
  backup_path: string | null;
}

/* ===========================
 * Phase 4: EDA Schemas
 * =========================== */

export interface DtypeCountItem {
  dtype: string;
  count: number;
}

export interface CardinalityItem {
  column: string;
  unique_values: number;
}

export interface FraudAnalysisSummary {
  available: boolean;
  fraud_count?: number | null;
  non_fraud_count?: number | null;
  fraud_percentage?: number | null;
  non_fraud_percentage?: number | null;
  is_highly_imbalanced?: boolean | null;
}

export interface EDASummaryResponse {
  dataset: string;
  sample_rows: number;
  total_rows: number;
  total_columns: number;
  missing_values: number;
  duplicate_rows: number;
  preview: Record<string, unknown>[];
  fraud_analysis: FraudAnalysisSummary;
  missing_top30: MissingColumnItem[];
  dtype_distribution: DtypeCountItem[];
  numeric_columns: string[];
  categorical_columns: string[];
  high_cardinality_top30: CardinalityItem[];
  has_transaction_amt: boolean;
  has_transaction_dt: boolean;
}

export interface HistogramBin {
  bin_start: number;
  bin_end: number;
  label: string;
  count: number;
}

export interface NumericStats {
  mean?: number | null;
  median?: number | null;
  min?: number | null;
  max?: number | null;
}

export interface FraudAmountBoxStats {
  status: string;
  count: number;
  min: number;
  q1: number;
  median: number;
  q3: number;
  max: number;
  mean: number;
}

export interface EDADistributionsResponse {
  dataset: string;
  sample_rows: number;
  has_transaction_amt: boolean;
  amount_stats?: NumericStats | null;
  amount_histogram: HistogramBin[];
  amount_by_fraud_boxplot: FraudAmountBoxStats[];
  has_transaction_dt: boolean;
  time_histogram: HistogramBin[];
}

export interface EDACorrelationResponse {
  dataset: string;
  sample_rows: number;
  columns: string[];
  matrix: (number | null)[][];
}

export interface CategoryCountItem {
  category: string;
  count: number;
}

export interface EDAFeatureResponse {
  dataset: string;
  sample_rows: number;
  column: string;
  feature_type: "numeric" | "categorical" | string;
  stats?: NumericStats | null;
  histogram: HistogramBin[];
  top_categories: CategoryCountItem[];
}

/* ===========================
 * Phase 5: Transactions & Prediction Schemas
 * =========================== */

export interface TransactionDatasetInfo {
  total_transactions: number;
  total_features: number;
  known_fraud_records?: number | null;
  has_transaction_id: boolean;
}

export interface TransactionListResponse {
  dataset: string;
  dataset_info: TransactionDatasetInfo;
  page: number;
  page_size: number;
  total: number;
  total_pages: number;
  items: Record<string, unknown>[];
}

export interface TransactionDetailResponse {
  dataset: string;
  transaction_id: number | string;
  actual_label?: number | null;
  record: Record<string, unknown>;
}

export interface SinglePredictRequest {
  dataset: string;
  transaction_id?: number | string | null;
  row_index?: number | null;
  sample_size?: number;
}

export interface SinglePredictResponse {
  dataset: string;
  transaction_id: number | string;
  predicted_class: number;
  prediction_label: "Fraud" | "Non-Fraud" | string;
  fraud_probability: number;
  non_fraud_probability: number;
  actual_label?: number | null;
  sample_graph_size: number;
  classification_threshold?: number;
}

export interface CustomPredictRequest {
  dataset?: string;
  features: Record<string, number>;
  sample_size?: number;
}

export interface BatchPredictRequest {
  dataset: string;
  count: number;
}

export interface BatchPredictionItem {
  transaction_id: number | string;
  predicted_class: number;
  prediction_label: "Fraud" | "Non-Fraud" | string;
  fraud_probability: number;
  non_fraud_probability: number;
  actual_label?: number | null;
  graph_node_index: number;
}

export interface BatchPredictResponse {
  dataset: string;
  scored_count: number;
  total_rows_in_file?: number | null;
  summary: Record<string, number>;
  predictions: BatchPredictionItem[];
  classification_threshold?: number;
}

/* ===========================
 * Phase 6: Graph Explorer Schemas
 * =========================== */

export type GraphLayoutType = "spring" | "circular" | "kamada_kawai" | "shell";

export interface GraphDatasetInfo {
  transactions: number;
  columns: number;
  fraud_transactions?: number | null;
}

export interface GraphStatistics {
  nodes: number;
  edges: number;
  density: number;
  connected_components: number;
  average_degree: number;
  fraud_nodes: number;
  non_fraud_nodes: number;
  fraud_rate_percentage: number;
}

export interface GraphNodeItem {
  id: string;
  is_fraud: number;
  degree: number;
  entity_value?: string | null;
  x: number;
  y: number;
}

export interface GraphEdgeItem {
  source: string;
  target: string;
  relationship_count: number;
  shared_entities: string[];
}

export interface TopDegreeNode {
  transaction_id: string;
  connections: number;
  is_fraud?: number | null;
}

export interface ComponentSummaryItem {
  component_id: number;
  nodes: number;
  edges: number;
  fraud_nodes: number;
  non_fraud_nodes: number;
  fraud_rate: number;
  fraud_present: boolean;
  sample_node_id?: string | null;
}

export interface FraudRingCandidate {
  component_id: number;
  total_nodes: number;
  fraud_nodes: number;
  risk_indicator: string;
  sample_node_id?: string | null;
}

export interface GraphNetworkResponse {
  dataset: string;
  entity_column: string;
  available_entity_columns: string[];
  layout: string;
  limit: number;
  dataset_info: GraphDatasetInfo;
  statistics: GraphStatistics;
  nodes: GraphNodeItem[];
  links: GraphEdgeItem[];
  top_degree_nodes: TopDegreeNode[];
  components: ComponentSummaryItem[];
  fraud_ring_candidates: FraudRingCandidate[];
}

/* ===========================
 * Phase 7: Explainability Schemas
 * =========================== */

export interface ExplainRequest {
  dataset: string;
  transaction_id: number | string;
  entity_column?: string | null;
  max_neighbors?: number;
  sample_size?: number;
  top_k?: number;
}

export interface ExplainPrediction {
  node_index: number;
  predicted_class: number;
  label: "Fraud" | "Non-Fraud" | string;
  non_fraud_probability: number;
  fraud_probability: number;
}

export interface FeatureImportanceItem {
  feature_index: number;
  feature_name: string;
  importance: number;
}

export interface EdgeImportanceItem {
  source_node: number;
  target_node: number;
  source_transaction_id?: number | string | null;
  target_transaction_id?: number | string | null;
  importance: number;
}

export interface ImportantNeighborItem {
  neighbor_node: number;
  neighbor_transaction_id?: number | string | null;
  importance: number;
}

export interface LocalGraphSummary {
  entity_column?: string | null;
  entity_value?: string | null;
  local_nodes: number;
  local_edges: number;
  local_fraud_nodes: number;
  nodes: GraphNodeItem[];
  links: GraphEdgeItem[];
}

export interface ExplainResponse {
  dataset: string;
  transaction_id: number | string;
  actual_label?: number | null;
  transaction_features: Record<string, unknown>;
  available_entity_columns: string[];
  local_graph: LocalGraphSummary;
  prediction: ExplainPrediction;
  feature_importance: FeatureImportanceItem[];
  edge_importance: EdgeImportanceItem[];
  important_neighbors: ImportantNeighborItem[];
}
