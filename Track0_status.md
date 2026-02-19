# Project Status: Hotel Order System App

## Overview
The **Hotel Order System App** is a basic implementation of a web application designed to allow guests, staff, and admins to interact with a hotel ordering system. It is built using FastAPI for the backend, React for the frontend, and SQLite as the database. The project is intentionally designed with flaws for learning and refactoring purposes.

---

## Current Features

### Backend (FastAPI)
- **Guest Features**:
  - View menu items.
  - Place orders.
  - View order status.
- **Staff Features**:
  - View all orders.
  - Update order statuses.
- **Admin Features**:
  - Add, edit, and delete menu items.

### Frontend (React)
- Basic UI for:
  - Viewing menu items.
  - Placing orders as a guest.
  - Viewing and updating order statuses as staff.
  - Managing menu items as an admin.

### Database (SQLite)
- Contains two tables:
  - `menu`: Stores menu items (id, name, description, price).
  - `orders`: Stores order details (id, guest name, items, status).

---

## Current Limitations and Known Issues
This project is an MVP with several intentional flaws for refactoring purposes. Below are the current limitations:

### Backend
1. **Poor Architecture**:
   - All code is in a single file (`main.py`).
   - No separation of concerns (business logic is mixed with API routes).
2. **Hardcoded Configurations**:
   - Database path and other configurations are hardcoded.
3. **No Input Validation**:
   - API endpoints do not validate incoming data.
4. **Synchronous Database Calls**:
   - Blocking database calls are used in asynchronous endpoints.
5. **No Error Handling**:
   - Errors are not properly handled, which may lead to crashes.
6. **No Authentication Middleware**:
   - Role-based access control is implemented using request body or query parameters, which is insecure.

### Frontend
1. **Minimal UI**:
   - The user interface is very basic with minimal styling.
2. **No State Management**:
   - No use of Redux or context for managing state.
3. **Hardcoded API Endpoints**:
   - API URLs are hardcoded in the frontend code.
4. **No Error Handling**:
   - No proper error messages or handling for failed API calls.

### Database
1. **No Migrations**:
   - Database schema is created manually using a `.sql` file.
2. **No Relationships**:
   - The database schema lacks relationships between tables.
3. **No Data Validation**:
   - The database does not enforce constraints like foreign keys or data types.

---

## Current Status
- **Backend**: Functional but flawed. All endpoints are working as intended but lack proper architecture, validation, and error handling.
- **Frontend**: Functional but basic. The UI is minimal and lacks proper state management or error handling.
- **Database**: Functional but lacks advanced features like migrations, relationships, and constraints.

---

## Next Steps
The following improvements are recommended for the next phase of development:
1. **Backend**:
   - Implement proper architecture with service and repository layers.
   - Add input validation using Pydantic models.
   - Replace synchronous database calls with asynchronous ones.
   - Add proper error handling and logging.
   - Implement secure authentication and role-based access control.
   - Use environment variables for configuration (e.g., database path, secrets).

2. **Frontend**:
   - Improve UI/UX with better styling and responsiveness.
   - Implement state management using Redux or React Context API.
   - Add proper error handling for API calls.
   - Use environment variables for API URLs.

3. **Database**:
   - Add migrations using tools like Alembic.
   - Implement relationships between tables (e.g., foreign keys).
   - Add constraints for data validation.

4. **Testing**:
   - Add unit tests for both backend and frontend.
   - Implement integration tests for API endpoints.

5. **Documentation**:
   - Improve documentation with detailed setup instructions and API specifications.

---

## Conclusion
The current implementation is a functional MVP with several intentional flaws. It serves as a starting point for refactoring and improving the system into a production-grade application.
