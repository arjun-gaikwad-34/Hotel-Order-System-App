/**
 * AdminView — feature component for admin users.
 *
 * Admin can manage orders (via OrderList with delete capability)
 * and manage menu items (add / remove).
 */

import React, { useState, useEffect, useCallback } from 'react';
import { useSelector, useDispatch } from 'react-redux';
import {
  fetchMenu,
  createMenuItem,
  deleteMenuItem,
  selectMenuItems,
  selectMenuLoading,
  selectMenuError,
} from '../../state/menuSlice';
import OrderList from './OrderList';
import Button from '../ui/Button';

function AdminView() {
  const dispatch = useDispatch();
  const menuItems = useSelector(selectMenuItems);
  const menuLoading = useSelector(selectMenuLoading);
  const menuError = useSelector(selectMenuError);

  const [itemName, setItemName] = useState('');
  const [itemPrice, setItemPrice] = useState('');
  const [itemDescription, setItemDescription] = useState('');
  const [message, setMessage] = useState(null);

  useEffect(() => {
    dispatch(fetchMenu());
  }, [dispatch]);

  const handleAddItem = useCallback(async () => {
    const name = itemName.trim();
    const price = parseFloat(itemPrice);

    if (!name) {
      setMessage({ type: 'error', text: 'Item name is required.' });
      return;
    }
    if (isNaN(price) || price < 0) {
      setMessage({ type: 'error', text: 'Enter a valid price.' });
      return;
    }

    setMessage(null);

    try {
      await dispatch(
        createMenuItem({
          name,
          price,
          description: itemDescription.trim() || undefined,
        }),
      ).unwrap();
      setMessage({ type: 'success', text: `"${name}" added to menu!` });
      setItemName('');
      setItemPrice('');
      setItemDescription('');
      dispatch(fetchMenu());
    } catch (err) {
      setMessage({ type: 'error', text: err || 'Failed to add item.' });
    }
  }, [dispatch, itemName, itemPrice, itemDescription]);

  const handleDeleteItem = useCallback(
    async (itemId, name) => {
      if (!window.confirm(`Delete "${name}" from the menu?`)) return;
      try {
        await dispatch(deleteMenuItem(itemId)).unwrap();
        dispatch(fetchMenu());
      } catch (err) {
        setMessage({ type: 'error', text: err || 'Failed to delete item.' });
      }
    },
    [dispatch],
  );

  return (
    <div>
      {/* ── Orders Management ── */}
      <OrderList role="admin" />

      {/* ── Menu Management ── */}
      <div style={{ padding: '16px', borderTop: '1px solid #e2e8f0' }}>
        <h2>Menu Management</h2>

        {menuError && (
          <div
            role="alert"
            style={{
              padding: '10px',
              marginBottom: '12px',
              backgroundColor: '#fed7d7',
              color: '#c53030',
              borderRadius: '4px',
            }}
          >
            {menuError}
          </div>
        )}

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

        <h3>Add Menu Item</h3>
        <div
          style={{
            display: 'flex',
            flexDirection: 'column',
            gap: '10px',
            maxWidth: '400px',
            marginBottom: '24px',
          }}
        >
          <input
            type="text"
            placeholder="Item Name"
            value={itemName}
            onChange={(e) => setItemName(e.target.value)}
            aria-label="Menu item name"
            style={{
              padding: '8px 12px',
              borderRadius: '4px',
              border: '1px solid #cbd5e0',
              fontSize: '0.9rem',
            }}
          />
          <input
            type="number"
            placeholder="Price"
            value={itemPrice}
            onChange={(e) => setItemPrice(e.target.value)}
            aria-label="Menu item price"
            min="0"
            step="0.01"
            style={{
              padding: '8px 12px',
              borderRadius: '4px',
              border: '1px solid #cbd5e0',
              fontSize: '0.9rem',
            }}
          />
          <input
            type="text"
            placeholder="Description (optional)"
            value={itemDescription}
            onChange={(e) => setItemDescription(e.target.value)}
            aria-label="Menu item description"
            style={{
              padding: '8px 12px',
              borderRadius: '4px',
              border: '1px solid #cbd5e0',
              fontSize: '0.9rem',
            }}
          />
          <Button onClick={handleAddItem}>Add Item</Button>
        </div>

        <h3>Current Menu</h3>
        {menuLoading && <p>Loading…</p>}
        {!menuLoading && menuItems.length === 0 && (
          <p style={{ color: '#718096', fontStyle: 'italic' }}>
            No menu items.
          </p>
        )}

        <ul style={{ listStyle: 'none', padding: 0 }}>
          {menuItems.map((item) => (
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
                alignItems: 'center',
              }}
            >
              <div>
                <strong>{item.name}</strong> — ${item.price.toFixed(2)}
                {item.description && (
                  <span
                    style={{
                      display: 'block',
                      fontSize: '0.8rem',
                      color: '#718096',
                    }}
                  >
                    {item.description}
                  </span>
                )}
              </div>
              <Button
                variant="danger"
                onClick={() => handleDeleteItem(item.id, item.name)}
                ariaLabel={`Delete ${item.name}`}
              >
                Delete
              </Button>
            </li>
          ))}
        </ul>
      </div>
    </div>
  );
}

export default AdminView;
