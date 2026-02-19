import React, { useState, useEffect } from 'react';
import { getMenu, createOrder, getOrders, updateOrderStatus } from './api';

function App() {
  const [menu, setMenu] = useState([]);
  const [orders, setOrders] = useState([]);
  const [role, setRole] = useState('guest');
  const [guestName, setGuestName] = useState('');
  const [orderItems, setOrderItems] = useState([]);

  useEffect(() => {
    fetchMenu();
  }, []);

  const fetchMenu = async () => {
    const data = await getMenu();
    setMenu(data.menu);
  };

  const handleOrder = async () => {
    await createOrder({ guest_name: guestName, items: orderItems });
    alert('Order placed!');
  };

  const fetchOrders = async () => {
    const data = await getOrders(role);
    setOrders(data.orders);
  };

  const handleUpdateOrder = async (orderId, status) => {
    await updateOrderStatus(orderId, status, role);
    alert('Order status updated!');
    fetchOrders();
  };

  return (
    <div>
      <h1>Hotel Order System</h1>
      <div>
        <label>Role: </label>
        <select value={role} onChange={(e) => setRole(e.target.value)}>
          <option value="guest">Guest</option>
          <option value="staff">Staff</option>
          <option value="admin">Admin</option>
        </select>
      </div>

      {role === 'guest' && (
        <div>
          <h2>Menu</h2>
          <ul>
            {menu.map((item) => (
              <li key={item.id}>{item.name} - ${item.price}</li>
            ))}
          </ul>
          <input
            type="text"
            placeholder="Your Name"
            value={guestName}
            onChange={(e) => setGuestName(e.target.value)}
          />
          <input
            type="text"
            placeholder="Order Items (comma separated)"
            value={orderItems}
            onChange={(e) => setOrderItems(e.target.value.split(','))}
          />
          <button onClick={handleOrder}>Place Order</button>
        </div>
      )}

      {role === 'staff' && (
        <div>
          <h2>Orders</h2>
          <button onClick={fetchOrders}>Refresh Orders</button>
          <ul>
            {orders.map((order) => (
              <li key={order.id}>
                {order.guest_name} - {order.items} - {order.status}
                <button onClick={() => handleUpdateOrder(order.id, 'Completed')}>
                  Mark as Completed
                </button>
              </li>
            ))}
          </ul>
        </div>
      )}

      {role === 'admin' && (
        <div>
          <h2>Admin Panel</h2>
          <input
            type="text"
            placeholder="Menu Item Name"
            onChange={(e) => setOrderItems([e.target.value])}
          />
          <input
            type="number"
            placeholder="Price"
            onChange={(e) => setGuestName(e.target.value)}
          />
          <button onClick={() => fetchMenu()}>Add Menu Item</button>
        </div>
      )}
    </div>
  );
}

export default App;