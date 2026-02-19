/**
 * Menu state slice — manages menu-related state and async thunks.
 */

import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import { menuApi } from '../services/api';

// ── Async Thunks ──

export const fetchMenu = createAsyncThunk(
  'menu/fetchAll',
  async (_, { rejectWithValue }) => {
    try {
      const data = await menuApi.getAll();
      return data;
    } catch (error) {
      return rejectWithValue(error.message);
    }
  },
);

export const createMenuItem = createAsyncThunk(
  'menu/create',
  async (payload, { rejectWithValue }) => {
    try {
      const data = await menuApi.create(payload);
      return data;
    } catch (error) {
      return rejectWithValue(error.message);
    }
  },
);

export const updateMenuItem = createAsyncThunk(
  'menu/update',
  async ({ itemId, payload }, { rejectWithValue }) => {
    try {
      const data = await menuApi.update(itemId, payload);
      return data;
    } catch (error) {
      return rejectWithValue(error.message);
    }
  },
);

export const deleteMenuItem = createAsyncThunk(
  'menu/delete',
  async (itemId, { rejectWithValue }) => {
    try {
      await menuApi.delete(itemId);
      return itemId;
    } catch (error) {
      return rejectWithValue(error.message);
    }
  },
);

// ── Slice ──

const initialState = {
  items: [],
  count: 0,
  loading: false,
  error: null,
};

const menuSlice = createSlice({
  name: 'menu',
  initialState,
  reducers: {
    clearMenuError: (state) => {
      state.error = null;
    },
  },
  extraReducers: (builder) => {
    // ── fetchMenu ──
    builder
      .addCase(fetchMenu.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(fetchMenu.fulfilled, (state, action) => {
        state.loading = false;
        state.items = action.payload.menu;
        state.count = action.payload.count;
      })
      .addCase(fetchMenu.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload || 'Failed to fetch menu';
      });

    // ── createMenuItem ──
    builder
      .addCase(createMenuItem.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(createMenuItem.fulfilled, (state) => {
        state.loading = false;
      })
      .addCase(createMenuItem.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload || 'Failed to create menu item';
      });

    // ── updateMenuItem ──
    builder
      .addCase(updateMenuItem.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(updateMenuItem.fulfilled, (state, action) => {
        state.loading = false;
        const updated = action.payload;
        if (updated && updated.id) {
          const index = state.items.findIndex((i) => i.id === updated.id);
          if (index !== -1) {
            state.items[index] = updated;
          }
        }
      })
      .addCase(updateMenuItem.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload || 'Failed to update menu item';
      });

    // ── deleteMenuItem ──
    builder
      .addCase(deleteMenuItem.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(deleteMenuItem.fulfilled, (state, action) => {
        state.loading = false;
        state.items = state.items.filter((i) => i.id !== action.payload);
        state.count -= 1;
      })
      .addCase(deleteMenuItem.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload || 'Failed to delete menu item';
      });
  },
});

export const { clearMenuError } = menuSlice.actions;

// ── Selectors ──
export const selectMenuItems = (state) => state.menu.items;
export const selectMenuCount = (state) => state.menu.count;
export const selectMenuLoading = (state) => state.menu.loading;
export const selectMenuError = (state) => state.menu.error;

export default menuSlice.reducer;
