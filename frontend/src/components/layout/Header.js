/**
 * Header layout component — application header with role selector.
 *
 * Layout components define page structure. They do not contain
 * business logic or manage domain state.
 */

import React from 'react';

/**
 * @param {{ role: string, onRoleChange: (role: string) => void }} props
 */
function Header({ role, onRoleChange }) {
  return (
    <header
      style={{
        padding: '16px 24px',
        backgroundColor: '#1a1a2e',
        color: '#fff',
        display: 'flex',
        justifyContent: 'space-between',
        alignItems: 'center',
      }}
    >
      <h1 style={{ margin: 0, fontSize: '1.5rem' }}>
        🏨 Hotel Order System
      </h1>
      <div>
        <label htmlFor="role-select" style={{ marginRight: '8px' }}>
          Role:
        </label>
        <select
          id="role-select"
          value={role}
          onChange={(e) => onRoleChange(e.target.value)}
          style={{
            padding: '6px 12px',
            borderRadius: '4px',
            border: 'none',
            fontSize: '0.9rem',
          }}
        >
          <option value="guest">Guest</option>
          <option value="staff">Staff</option>
          <option value="admin">Admin</option>
        </select>
      </div>
    </header>
  );
}

export default Header;