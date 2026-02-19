/**
 * GuestView — feature component for guest users.
 *
 * Displays the menu and a form for placing new orders.
 * This replaces the guest branch inside the old God Component.
 */

import React, { useState, useEffect, useCallback } from 'react';
import { useSelector, useDispatch } from 'react-redux';
import { fetchMenu, selectMenuItems, selectMenuLoading } from '../../state/menuSlice';
import { createOrder } from '../../state/orderSlice';
import Button from '../ui/Button';

function GuestView() {
  const dispatch = useDispatch();
  const menu = useSelector(selectMenuItems);
  const menuLoading = useSelector(selectMenuLoading);

  const [guestName, setGuestName] = useState('');
  const [orderItems, setOrderItems] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const [message, setMessage] = useState(null);

  useEffect(() => {
    dispatch(fetchMenu());
  }, [dispatch]);

  const handlePlaceOrder = useCallback(async () => {
    const trimmedName = guestName.trim();
    const items = orderItems
      .split(',')
      .map((i) => i.trim())
      .filter(Boolean);

    if (!trimmedName) {
      setMessage({ type: 'error', text: 'Please enter your name.' });
      return;
    }
    if (items.length === 0) {
      setMessage({ type: 'error', text: 'Please enter at least one item.' });
      return;
    }

    setSubmitting(true);
    setMessage(null);

    try {
      await dispatch(
        createOrder({ guest_name: trimmedName, items }),
      ).unwrap();
      setMessage({ type: 'success', text: 'Order placed successfully!' });
      setGuestName('');
      setOrderItems('');
    } catch (err) {
      setMessage({ type: 'error', text: err || 'Failed to place order.' });
    } finally {
      setSubmitting(false);
    }
  }, [dispatch, guestName, orderItems]);

  return (
    <div style={{ padding: '16px' }}>
      <h2>Menu</h2>

      {menuLoading && <p>Loading menu…</p>}

      {!menuLoading && menu.length === 0 && (
        <p style={{ color: '#718096', fontStyle: 'italic' }}>
          No menu items available.
        </p>
      )}

      <ul style={{ listStyle: 'none', padding: 0 }}>
        {menu.map((item) => (
          <li
            key={item.id}
            style={{
              padding: '10px 14px',
              marginBottom: '6px',
              backgroundColor: '#f7fafc',
              borderRadius: '4px',
              border: '1px solid #e2e8f0',
              display: 'flex',
              justifyContent: 'space-between',
            }}
          >
            <span>{item.name}</span>
            <span style={{ fontWeight: 600 }}>${item.price.toFixed(2)}</span>
          </li>
        ))}
      </ul>

      <h3 style={{ marginTop: '24px' }}>Place an Order</h3>

      {message && (
        <div
          role="alert"
          style={{
            padding: '10px',
            marginBottom: '12px',
            borderRadius: '4px',
            backgroundColor:
              message.type === 'error' ? '#fed7d7' : '#c6f6d5',
            color: message.type === 'error' ? '#c53030' : '#276749',
          }}
        >
          {message.text}
        </div>
      )}

      <div style={{ display: 'flex', flexDirection: 'column', gap: '10px', maxWidth: '400px' }}>
        <input
          type="text"
          placeholder="Your Name"
          value={guestName}
          onChange={(e) => setGuestName(e.target.value)}
          aria-label="Guest name"
          style={{
            padding: '8px 12px',
            borderRadius: '4px',
            border: '1px solid #cbd5e0',
            fontSize: '0.9rem',
          }}
        />
        <input
          type="text"
          placeholder="Order Items (comma separated)"
          value={orderItems}
          onChange={(e) => setOrderItems(e.target.value)}
          aria-label="Order items"
          style={{
            padding: '8px 12px',
            borderRadius: '4px',
            border: '1px solid #cbd5e0',
            fontSize: '0.9rem',
          }}
        />
        <Button onClick={handlePlaceOrder} disabled={submitting}>
          {submitting ? 'Placing Order…' : 'Place Order'}
        </Button>
      </div>
    </div>
  );
}

export default GuestView;
