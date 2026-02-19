/**
 * Button UI component — reusable, presentational button.
 *
 * UI components are purely presentational. They receive all data
 * and callbacks via props. No business logic, no API calls,
 * no direct state management.
 */

import React from 'react';

const VARIANT_STYLES = {
  primary: {
    backgroundColor: '#4361ee',
    color: '#fff',
    border: 'none',
  },
  secondary: {
    backgroundColor: '#e2e8f0',
    color: '#1a202c',
    border: '1px solid #cbd5e0',
  },
  danger: {
    backgroundColor: '#e53e3e',
    color: '#fff',
    border: 'none',
  },
  success: {
    backgroundColor: '#38a169',
    color: '#fff',
    border: 'none',
  },
};

/**
 * @param {{
 *   children: React.ReactNode,
 *   onClick?: () => void,
 *   variant?: 'primary' | 'secondary' | 'danger' | 'success',
 *   disabled?: boolean,
 *   type?: 'button' | 'submit' | 'reset',
 *   ariaLabel?: string,
 * }} props
 */
function Button({
  children,
  onClick,
  variant = 'primary',
  disabled = false,
  type = 'button',
  ariaLabel,
}) {
  const variantStyle = VARIANT_STYLES[variant] || VARIANT_STYLES.primary;

  return (
    <button
      type={type}
      onClick={onClick}
      disabled={disabled}
      aria-label={ariaLabel}
      style={{
        ...variantStyle,
        padding: '8px 16px',
        borderRadius: '4px',
        fontSize: '0.9rem',
        cursor: disabled ? 'not-allowed' : 'pointer',
        opacity: disabled ? 0.6 : 1,
        transition: 'opacity 0.2s',
      }}
    >
      {children}
    </button>
  );
}

export default Button;