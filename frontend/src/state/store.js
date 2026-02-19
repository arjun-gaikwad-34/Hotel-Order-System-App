/**
 * Redux store — single source of truth for client-side state.
 *
 * All slices are registered here. Components use useSelector /
 * useDispatch from react-redux to read state and dispatch actions.
 */

import { configureStore } from '@reduxjs/toolkit';
import orderReducer from './orderSlice';
import menuReducer from './menuSlice';

const store = configureStore({
  reducer: {
    orders: orderReducer,
    menu: menuReducer,
  },
  devTools: process.env.NODE_ENV !== 'production',
});

export default store;