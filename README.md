# Hotel Order System App

This is a simple Hotel Order System App built with FastAPI (backend), React (frontend), and SQLite (database). It allows guests to browse menu items and place orders, staff to view and update order statuses, and admins to manage menu items.

## Setup Instructions

### Backend
1. Navigate to the `backend` folder:
   ```bash
   cd backend
   ```
2. Install the required Python packages (FastAPI and Uvicorn):
   ```bash
   pip install fastapi uvicorn
   ```
3. Run the FastAPI server:
   ```bash
   uvicorn main:app --reload
   ```

### Database
1. Navigate to the `database` folder:
   ```bash
   cd database
   ```
2. Create the SQLite database:
   ```bash
   sqlite3 hotel_orders.db < schema.sql
   ```

### Frontend
1. Navigate to the `frontend` folder:
   ```bash
   cd frontend
   ```
2. Install dependencies:
   ```bash
   npm install
   ```
3. Start the React development server:
   ```bash
   npm start
   ```

### Accessing the App
1. Open your browser and navigate to `http://localhost:3000` to access the frontend.
2. The backend API will be running at `http://localhost:8000`.

## Notes
- This is a basic implementation with several intentional flaws for learning purposes.
- Authentication is not implemented properly.
- Error handling and input validation are minimal.
- The app is not optimized for production use.