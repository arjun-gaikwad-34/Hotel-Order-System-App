import axios from 'axios';

// Placeholder for API abstraction layer
// This file will define functions to interact with the backend API.

const apiClient = axios.create({
    baseURL: process.env.REACT_APP_API_BASE_URL || 'http://localhost:8000',
    headers: {
        'Content-Type': 'application/json',
    },
});

// Example API call
export const fetchOrders = async () => {
    const response = await apiClient.get('/orders');
    return response.data;
};

export default apiClient;