export const userRoles = ["requester", "approver", "finance", "admin"] as const;
export const requestTypes = ["PR", "PO"] as const;
export const requestPriorities = ["low", "medium", "high", "critical"] as const;
export const requestStatuses = [
  "draft",
  "pending_manager",
  "pending_finance",
  "approved",
  "rejected",
  "cancelled",
  "integration_pending",
  "integration_failed",
  "completed",
] as const;

export type UserRole = (typeof userRoles)[number];
export type RequestType = (typeof requestTypes)[number];
export type RequestPriority = (typeof requestPriorities)[number];
export type RequestStatus = (typeof requestStatuses)[number];

export interface AuthUser {
  id: string;
  name: string;
  email: string;
  role: UserRole;
  department: string;
  is_active: boolean;
}

export interface UserSummary {
  id: string;
  name: string;
  email: string;
  role: UserRole;
  department: string;
}

export interface PurchaseItem {
  id: string;
  description: string;
  quantity: number;
  unit_price: number;
  total_price: number;
  material_code: string;
}

export interface ApprovalStep {
  id: string;
  approver_id: string;
  approval_level: number;
  status: string;
  comment: string | null;
  decided_at: string | null;
  approver: UserSummary;
}

export interface AuditLog {
  id: string;
  user_id: string;
  entity_type: string;
  entity_id: string;
  action: string;
  previous_state: Record<string, unknown> | null;
  new_state: Record<string, unknown> | null;
  metadata?: Record<string, unknown> | null;
  created_at: string;
}

export interface PurchaseRequest {
  id: string;
  external_id: string | null;
  request_type: RequestType;
  requester_id: string;
  department: string;
  cost_center: string;
  supplier_name: string;
  currency: string;
  total_amount: number;
  priority: RequestPriority;
  justification: string;
  status: RequestStatus;
  current_approval_level: number;
  created_at: string;
  updated_at: string;
  attachments: Array<{ name: string; type: string }> | null;
  requester: UserSummary;
  items: PurchaseItem[];
  approval_steps: ApprovalStep[];
  audit_logs: AuditLog[];
}

export interface PaginatedResponse<T> {
  items: T[];
  meta: {
    page: number;
    page_size: number;
    total: number;
  };
}

export interface DashboardSummary {
  pending_requests: number;
  pending_amount: number;
  approved_requests: number;
  rejected_requests: number;
  average_approval_hours: number;
  integration_failures: number;
}

export interface ApprovalMetricPoint {
  label: string;
  approved: number;
  rejected: number;
}

export interface SpendByDepartmentPoint {
  department: string;
  amount: number;
}

export interface RecentActivityItem {
  id: string;
  action: string;
  entity_type: string;
  entity_id: string;
  actor_name: string;
  created_at: string;
}

export interface IntegrationEvent {
  id: string;
  source: string;
  event_type: string;
  payload: Record<string, unknown>;
  status: string;
  retry_count: number;
  error_message: string | null;
  created_at: string;
  processed_at: string | null;
}

export interface IntegrationStatusSummary {
  total: number;
  failed: number;
  pending: number;
  processed: number;
  events: IntegrationEvent[];
}

export interface AdminUser {
  id: string;
  name: string;
  email: string;
  role: UserRole;
  department: string;
  is_active: boolean;
}

export interface ApprovalRule {
  id: string;
  code: string;
  name: string;
  description: string;
  config: Record<string, unknown>;
  is_active: boolean;
}

export interface AuthTokens {
  access_token: string;
  refresh_token: string;
  token_type: string;
}

export const statusLabels: Record<RequestStatus, string> = {
  draft: "Draft",
  pending_manager: "Pending Manager",
  pending_finance: "Pending Finance",
  approved: "Approved",
  rejected: "Rejected",
  cancelled: "Cancelled",
  integration_pending: "Integration Pending",
  integration_failed: "Integration Failed",
  completed: "Completed",
};

export const priorityLabels: Record<RequestPriority, string> = {
  low: "Low",
  medium: "Medium",
  high: "High",
  critical: "Critical",
};
