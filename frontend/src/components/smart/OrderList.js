/**
 * OrderList smart component — manages state and logic for orders.
 *
 * Smart components connect to the store, dispatch actions, and
 * pass data down to presentational (UI) components. They contain
 * orchestration logic but not business rules.
 */

import React, { useEffect, useCallback } from 'react';
import { useSelector, useDispatch } from 'react-redux';
import {
  fetchOrders,
  updateOrderStatus,
  deleteOrder,
  selectOrders,
  selectOrdersLoading,
  selectOrdersError,
  clearError,
} from '../../state/orderSlice';
import Button from '../ui/Button';

/**
 * Status badge — maps order status to colour.
 */
const STATUS_COLORS = {
  Pending: '#f6ad55',
  Confirmed: '#4299e1',
  Preparing: '#9f7aea',
  Ready: '#48bb78',
  Completed: '#a0aec0',
  Cancelled: '#fc8181',
};

function StatusBadge({ status }) {
  return (
    <span
      style={{
        display: 'inline-block',
        padding: '2px 10px',
        borderRadius: '12px',
        fontSize: '0.8rem',
        fontWeight: 600,
        color: '#fff',
        backgroundColor: STATUS_COLORS[status] || '#a0aec0',
      }}
    >
      {status}
    </span>
  );
}

/**
 * Valid next status transitions (mirrors backend state machine).
 */
const NEXT_STATUS = {
  Pending: 'Confirmed',
  Confirmed: 'Preparing',
  Preparing: 'Ready',
  Ready: 'Completed',
};

/**
 * @param {{ role: string }} props
 */
function OrderList({ role }) {
  const dispatch = useDispatch();
  const orders = useSelector(selectOrders);
  const loading = useSelector(selectOrdersLoading);
  const error = useSelector(selectOrdersError);

  useEffect(() => {
    dispatch(fetchOrders());
  }, [dispatch]);

  const handleRefresh = useCallback(() => {
    dispatch(fetchOrders());
  }, [dispatch]);

  const handleAdvanceStatus = useCallback(
    (orderId, currentStatus) => {
      const nextStatus = NEXT_STATUS[currentStatus];
      if (nextStatus) {
        dispatch(updateOrderStatus({ orderId, status: nextStatus })).then(
          () => {
            dispatch(fetchOrders());
          },
        );
      }
    },
    [dispatch],
  );

  const handleCancel = useCallback(
    (orderId) => {
      dispatch(updateOrderStatus({ orderId, status: 'Cancelled' })).then(
        () => {
          dispatch(fetchOrders());
        },
      );
    },
    [dispatch],
  );

  const handleDelete = useCallback(
    (orderId) => {
      if (window.confirm('Are you sure you want to delete this order?')) {
        dispatch(deleteOrder(orderId));
      }
    },
    [dispatch],
  );

  const handleDismissError = useCallback(() => {
    dispatch(clearError());
  }, [dispatch]);

  return (
    <div style={{ padding: '16px' }}>
      <div
        style={{
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          marginBottom: '16px',
        }}
      >
        <h2 style={{ margin: 0 }}>Orders</h2>
        <Button onClick={handleRefresh} variant="secondary" disabled={loading}>
          {loading ? 'Loading…' : 'Refresh'}
        </Button>
      </div>

      {error && (
        <div
          role="alert"
          style={{
            padding: '12px',
            marginBottom: '16px',
            backgroundColor: '#fed7d7',
            color: '#c53030',
            borderRadius: '4px',
            display: 'flex',
            justifyContent: 'space-between',
            alignItems: 'center',
          }}
        >
          <span>{error}</span>
          <Button variant="danger" onClick={handleDismissError}>
            Dismiss
          </Button>
        </div>
      )}

      {orders.length === 0 && !loading && (
        <p style={{ color: '#718096', fontStyle: 'italic' }}>
          No orders found.
        </p>
      )}

      <ul style={{ listStyle: 'none', padding: 0, margin: 0 }}>
        {orders.map((order) => (
          <li
            key={order.id}
            style={{
              padding: '12px 16px',
              marginBottom: '8px',
              backgroundColor: '#f7fafc',
              borderRadius: '6px',
              border: '1px solid #e2e8f0',
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'center',
              flexWrap: 'wrap',
              gap: '8px',
            }}
          >
            <div>
              <strong>#{order.id}</strong> — {order.guest_name}
              <br />
              <span style={{ fontSize: '0.85rem', color: '#718096' }}>
                {Array.isArray(order.items)
                  ? order.items.join(', ')
                  : order.items}
              </span>
            </div>

            <div
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: '8px',
              }}
            >
              <StatusBadge status={order.status} />

              {/* Staff/Admin can advance status */}
              {(role === 'staff' || role === 'admin') &&
                NEXT_STATUS[order.status] && (
                  <Button
                    variant="primary"
                    onClick={() =>
                      handleAdvanceStatus(order.id, order.status)
                    }
                    ariaLabel={`Advance order ${order.id} to ${NEXT_STATUS[order.status]}`}
                  >
                    → {NEXT_STATUS[order.status]}
                  </Button>
                )}

              {/* Staff/Admin can cancel non-terminal orders */}
              {(role === 'staff' || role === 'admin') &&
                order.status !== 'Completed' &&
                order.status !== 'Cancelled' && (
                  <Button
                    variant="danger"
                    onClick={() => handleCancel(order.id)}
                    ariaLabel={`Cancel order ${order.id}`}
                  >
                    Cancel
                  </Button>
                )}

              {/* Admin can delete any order */}
              {role === 'admin' && (
                <Button
                  variant="danger"
                  onClick={() => handleDelete(order.id)}
                  ariaLabel={`Delete order ${order.id}`}
                >
                  Delete
                </Button>
              )}
            </div>
          </li>
        ))}
      </ul>
    </div>
  );
}

export default OrderList;