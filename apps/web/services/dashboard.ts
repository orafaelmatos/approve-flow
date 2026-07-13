import type {
  ApprovalMetricPoint,
  DashboardSummary,
  RecentActivityItem,
  SpendByDepartmentPoint,
} from "@procureflow/shared";

import { apiRequest } from "@/services/api-client";

export const dashboardKeys = {
  summary: ["dashboard", "summary"] as const,
  approvalMetrics: ["dashboard", "approval-metrics"] as const,
  spendByDepartment: ["dashboard", "spend-by-department"] as const,
  recentActivity: ["dashboard", "recent-activity"] as const,
};

export const getDashboardSummary = () => apiRequest<DashboardSummary>("/dashboard/summary");
export const getApprovalMetrics = () => apiRequest<ApprovalMetricPoint[]>("/dashboard/approval-metrics");
export const getSpendByDepartment = () => apiRequest<SpendByDepartmentPoint[]>("/dashboard/spend-by-department");
export const getRecentActivity = () => apiRequest<RecentActivityItem[]>("/dashboard/recent-activity");

