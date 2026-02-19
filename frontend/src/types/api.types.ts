/**
 * API types — mirrors backend DTOs exactly.
 *
 * These types are the frontend's contract with the backend API.
 * They should be generated from OpenAPI in production; for now,
 * they are manually maintained to match backend schemas.
 */

// ── Order Types ──

export interface CreateOrderPayload {
  guest_name: string;
  items: string[];
}

export interface UpdateOrderStatusPayload {
  status: OrderStatusValue;
}

export interface OrderResponse {
  id: number;
  guest_name: string;
  items: string[];
  status: string;
}

export interface OrderListResponse {
  orders: OrderResponse[];
  count: number;
}

export type OrderStatusValue =
  | 'Pending'
  | 'Confirmed'
  | 'Preparing'
  | 'Ready'
  | 'Completed'
  | 'Cancelled';

// ── Menu Types ──

export interface CreateMenuItemPayload {
  name: string;
  price: number;
  description?: string;
}

export interface UpdateMenuItemPayload {
  name?: string;
  price?: number;
  description?: string;
}

export interface MenuItemResponse {
  id: number;
  name: string;
  price: number;
  description: string;
}

export interface MenuListResponse {
  menu: MenuItemResponse[];
  count: number;
}

// ── Shared Types ──

export interface MessageResponse {
  message: string;
  id?: number;
}

export interface ApiError {
  error: {
    code: number;
    message: string;
    path: string;
  };
}
