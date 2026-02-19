/**
 * API abstraction layer — single source of truth for all backend calls.
 *
 * This replaces the legacy frontend/api.js (which hardcoded URLs).
 * All API calls go through this module. Components never call
 * fetch/axios directly.
 *
 * Error handling is centralized here so components receive clean
 * data or thrown errors — never raw HTTP responses.
 */

import axios from 'axios';

// ── Axios Client Configuration ──

const apiClient = axios.create({
  baseURL: process.env.REACT_APP_API_BASE_URL || 'http://localhost:8000/api/v1',
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 10000, // 10 second timeout
});

// ── Request Interceptor: attach auth token ──

apiClient.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('auth_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error),
);

// ── Response Interceptor: normalize errors ──

apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response) {
      // Server responded with an error status
      const message =
        error.response.data?.error?.message ||
        error.response.data?.detail ||
        'An unexpected error occurred.';
      const normalizedError = new Error(message);
      normalizedError.status = error.response.status;
      return Promise.reject(normalizedError);
    }
    if (error.request) {
      // Network error — no response received
      return Promise.reject(new Error('Network error. Please check your connection.'));
    }
    return Promise.reject(error);
  },
);

// ── Order API ──

export const orderApi = {
  /**
   * Fetch all orders.
   * @returns {Promise<{orders: Array, count: number}>}
   */
  getAll: async () => {
    const response = await apiClient.get('/orders');
    return response.data;
  },

  /**
   * Fetch a single order by ID.
   * @param {number} orderId
   * @returns {Promise<Object>}
   */
  getById: async (orderId) => {
    const response = await apiClient.get(`/orders/${orderId}`);
    return response.data;
  },

  /**
   * Create a new order.
   * @param {{ guest_name: string, items: string[] }} payload
   * @returns {Promise<{ message: string, id: number }>}
   */
  create: async (payload) => {
    const response = await apiClient.post('/orders', payload);
    return response.data;
  },

  /**
   * Update the status of an order.
   * @param {number} orderId
   * @param {string} status
   * @returns {Promise<Object>}
   */
  updateStatus: async (orderId, status) => {
    const response = await apiClient.patch(`/orders/${orderId}/status`, {
      status,
    });
    return response.data;
  },

  /**
   * Delete an order.
   * @param {number} orderId
   * @returns {Promise<{ message: string }>}
   */
  delete: async (orderId) => {
    const response = await apiClient.delete(`/orders/${orderId}`);
    return response.data;
  },
};

// ── Menu API ──

export const menuApi = {
  /**
   * Fetch all menu items.
   * @returns {Promise<{menu: Array, count: number}>}
   */
  getAll: async () => {
    const response = await apiClient.get('/menu');
    return response.data;
  },

  /**
   * Fetch a single menu item by ID.
   * @param {number} itemId
   * @returns {Promise<Object>}
   */
  getById: async (itemId) => {
    const response = await apiClient.get(`/menu/${itemId}`);
    return response.data;
  },

  /**
   * Create a new menu item.
   * @param {{ name: string, price: number, description?: string }} payload
   * @returns {Promise<{ message: string, id: number }>}
   */
  create: async (payload) => {
    const response = await apiClient.post('/menu', payload);
    return response.data;
  },

  /**
   * Update a menu item.
   * @param {number} itemId
   * @param {{ name?: string, price?: number, description?: string }} payload
   * @returns {Promise<Object>}
   */
  update: async (itemId, payload) => {
    const response = await apiClient.patch(`/menu/${itemId}`, payload);
    return response.data;
  },

  /**
   * Delete a menu item.
   * @param {number} itemId
   * @returns {Promise<{ message: string }>}
   */
  delete: async (itemId) => {
    const response = await apiClient.delete(`/menu/${itemId}`);
    return response.data;
  },
};

export default apiClient;