/**
 * App — application root component.
 *
 * Responsibilities:
 *   1. Wrap the component tree in Redux Provider
 *   2. Render layout (Header)
 *   3. Conditionally render the feature view based on role
 *
 * This is the Track 2 replacement for the original God Component.
 * Each role-specific UI lives in its own Smart component.
 */

import React, { useState } from 'react';
import { Provider } from 'react-redux';
import store from './src/state/store';

import Header from './src/components/layout/Header';
import GuestView from './src/components/smart/GuestView';
import StaffView from './src/components/smart/StaffView';
import AdminView from './src/components/smart/AdminView';

/**
 * Maps role string → feature component.
 * Adding a new role only requires a new entry here and a new view file.
 */
const VIEW_BY_ROLE = {
  guest: GuestView,
  staff: StaffView,
  admin: AdminView,
};

function App() {
  const [role, setRole] = useState('guest');

  const ActiveView = VIEW_BY_ROLE[role] || GuestView;

  return (
    <Provider store={store}>
      <div
        style={{
          minHeight: '100vh',
          backgroundColor: '#edf2f7',
          fontFamily: "'Segoe UI', Tahoma, Geneva, Verdana, sans-serif",
        }}
      >
        <Header role={role} onRoleChange={setRole} />

        <main style={{ maxWidth: '960px', margin: '0 auto', padding: '16px' }}>
          <ActiveView />
        </main>
      </div>
    </Provider>
  );
}

export default App;