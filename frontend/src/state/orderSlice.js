/**
 * Order state slice — manages order-related state and async thunks.
 *
 * All order data flows through this slice. Components dispatch
 * actions; the slice handles API calls and state updates.
 */

import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import { orderApi } from '../services/api';

// ── Async Thunks ──

export const fetchOrders = createAsyncThunk(
  'orders/fetchAll',
  async (_, { rejectWithValue }) => {
    try {
      const data = await orderApi.getAll();
      return data;
    } catch (error) {
      return rejectWithValue(error.message);
    }
  },
);

export const fetchOrderById = createAsyncThunk(
  'orders/fetchById',
  async (orderId, { rejectWithValue }) => {
    try {
      const data = await orderApi.getById(orderId);
      return data;
    } catch (error) {
      return rejectWithValue(error.message);
    }
  },
);

export const createOrder = createAsyncThunk(
  'orders/create',
  async (payload, { rejectWithValue }) => {
    try {
      const data = await orderApi.create(payload);
      return data;
    } catch (error) {
      return rejectWithValue(error.message);
    }
  },
);

export const updateOrderStatus = createAsyncThunk(
  'orders/updateStatus',
  async ({ orderId, status }, { rejectWithValue }) => {
    try {
      const data = await orderApi.updateStatus(orderId, status);
      return data;
    } catch (error) {
      return rejectWithValue(error.message);
    }
  },
);

export const deleteOrder = createAsyncThunk(
  'orders/delete',
  async (orderId, { rejectWithValue }) => {
    try {
      await orderApi.delete(orderId);
      return orderId;
    } catch (error) {
      return rejectWithValue(error.message);
    }
  },
);

// ── Slice ──

const initialState = {
  items: [],
  count: 0,
  selectedOrder: null,
  loading: false,
  error: null,
};

const orderSlice = createSlice({
  name: 'orders',
  initialState,
  reducers: {
    clearError: (state) => {
      state.error = null;
    },
    clearSelectedOrder: (state) => {
      state.selectedOrder = null;
    },
  },
  extraReducers: (builder) => {
    // ── fetchOrders ──
    builder
      .addCase(fetchOrders.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(fetchOrders.fulfilled, (state, action) => {
        state.loading = false;
        state.items = action.payload.orders;
        state.count = action.payload.count;
      })
      .addCase(fetchOrders.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload || 'Failed to fetch orders';
      });

    // ── fetchOrderById ──
    builder
      .addCase(fetchOrderById.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(fetchOrderById.fulfilled, (state, action) => {
        state.loading = false;
        state.selectedOrder = action.payload;
      })
      .addCase(fetchOrderById.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload || 'Failed to fetch order';
      });

    // ── createOrder ──
    builder
      .addCase(createOrder.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(createOrder.fulfilled, (state) => {
        state.loading = false;
      })
      .addCase(createOrder.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload || 'Failed to create order';
      });

    // ── updateOrderStatus ──
    builder
      .addCase(updateOrderStatus.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(updateOrderStatus.fulfilled, (state, action) => {
        state.loading = false;
        // Update the item in place
        const updated = action.payload;
        if (updated && updated.id) {
          const index = state.items.findIndex((o) => o.id === updated.id);
          if (index !== -1) {
            state.items[index] = updated;
          }
        }
      })
      .addCase(updateOrderStatus.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload || 'Failed to update order status';
      });

    // ── deleteOrder ──
    builder
      .addCase(deleteOrder.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(deleteOrder.fulfilled, (state, action) => {
        state.loading = false;
        state.items = state.items.filter((o) => o.id !== action.payload);
        state.count -= 1;
      })
      .addCase(deleteOrder.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload || 'Failed to delete order';
      });
  },
});

export const { clearError, clearSelectedOrder } = orderSlice.actions;

// ── Selectors ──
export const selectOrders = (state) => state.orders.items;
export const selectOrdersCount = (state) => state.orders.count;
export const selectOrdersLoading = (state) => state.orders.loading;
export const selectOrdersError = (state) => state.orders.error;
export const selectSelectedOrder = (state) => state.orders.selectedOrder;

export default orderSlice.reducer;
