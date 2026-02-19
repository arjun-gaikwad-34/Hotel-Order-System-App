/**
 * StaffView — feature component for staff users.
 *
 * Staff can view all orders and advance their status through
 * the state machine. Delegates rendering to OrderList.
 */

import React from 'react';
import OrderList from './OrderList';

function StaffView() {
  return (
    <div>
      <OrderList role="staff" />
    </div>
  );
}

export default StaffView;
