// Copyright (c) 2026 Ankan Ghosh
// All rights reserved.

import { type ClassValue, clsx } from "clsx";
import { twMerge } from "tailwind-merge";
import { format, formatDistanceToNow } from "date-fns";

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

export function formatDate(date: string | Date): string {
  return format(new Date(date), "MMM dd, yyyy");
}

export function formatDateTime(date: string | Date): string {
  return format(new Date(date), "MMM dd, yyyy HH:mm");
}

export function formatRelativeTime(date: string | Date): string {
  return formatDistanceToNow(new Date(date), { addSuffix: true });
}

export function formatCurrency(value: number): string {
  return new Intl.NumberFormat("en-US", {
    style: "currency",
    currency: "USD",
  }).format(value);
}

export function getRiskColor(risk: string): string {
  switch (risk.toLowerCase()) {
    case "low":
      return "text-green-400";
    case "medium":
      return "text-amber-400";
    case "high":
      return "text-red-400";
    default:
      return "text-gray-400";
  }
}

export function getRiskBadgeClass(risk: string): string {
  switch (risk.toLowerCase()) {
    case "low":
      return "risk-low";
    case "medium":
      return "risk-medium";
    case "high":
      return "risk-high";
    default:
      return "";
  }
}

export function getStatusColor(status: string): string {
  switch (status.toLowerCase()) {
    case "active":
      return "text-green-400";
    case "in_maintenance":
      return "text-amber-400";
    case "retired":
      return "text-gray-400";
    default:
      return "text-gray-400";
  }
}

export function getStatusBadgeClass(status: string): string {
  switch (status.toLowerCase()) {
    case "active":
      return "status-active";
    case "in_maintenance":
      return "status-maintenance";
    case "retired":
      return "status-retired";
    default:
      return "";
  }
}

export function getConditionColor(score: number): string {
  if (score >= 80) return "text-green-400";
  if (score >= 60) return "text-amber-400";
  return "text-red-400";
}

