export type SourceType = 'government' | 'wholesale' | 'retail' | 'crowd';
export type UserRole = 'OPERATOR' | 'ADMIN';

export interface AuthUser {
  username: string;
  role: UserRole;
}

export interface RegionalRow {
  commodity: string;
  region: string;
  avg_price: number;
  min_price: number;
  max_price: number;
  samples: number;
}

export interface OutlierRow {
  id: number;
  commodity_name: string;
  region: string;
  source_name: string;
  normalized_price: number;
  outlier_score: number;
}

export interface RecentObservation {
  id: number;
  commodity_name: string;
  region: string;
  source_name: string;
  raw_product_name: string;
  raw_unit: string;
  normalized_price: number;
  standard_unit: string;
  is_outlier: boolean;
}

export interface PlotlyTrace {
  x: string[];
  y: number[];
  name: string;
  type: string;
}

export interface OverviewData {
  metrics: {
    total_observations: number;
    tracked_commodities: number;
    active_sources: number;
    outlier_alerts: number;
  };
  sources: Array<{ id: number; name: string; source_type: string; confidence_score: number }>;
  regional_comparison: RegionalRow[];
  outliers: OutlierRow[];
  recent_observations: RecentObservation[];
  plotly_chart?: { data: PlotlyTrace[]; layout?: Record<string, unknown> };
}
