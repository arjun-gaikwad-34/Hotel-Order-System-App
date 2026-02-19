const API_URL = 'http://localhost:8000';

export const getMenu = async () => {
  const response = await fetch(`${API_URL}/getMenu`);
  return response.json();
};

export const createOrder = async (order) => {
  const response = await fetch(`${API_URL}/createOrder`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(order),
  });
  return response.json();
};

export const getOrders = async (role) => {
  const response = await fetch(`${API_URL}/getOrders?role=${role}`);
  return response.json();
};

export const updateOrderStatus = async (orderId, status, role) => {
  const response = await fetch(`${API_URL}/updateOrderStatus?order_id=${orderId}&status=${status}&role=${role}`, {
    method: 'POST',
  });
  return response.json();
};