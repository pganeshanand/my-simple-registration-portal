import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import './Dashboard.css';

const API_URL = process.env.REACT_APP_API_URL || '';

function Dashboard() {
  const navigate = useNavigate();
  const [users, setUsers] = useState([]);
  const [filteredUsers, setFilteredUsers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [message, setMessage] = useState({ text: '', type: '' });
  const [sortConfig, setSortConfig] = useState({ key: null, direction: 'asc' });
  const [filters, setFilters] = useState({
    firstName: '',
    lastName: '',
    email: '',
    country: ''
  });

  useEffect(() => {
    fetchUsers();
  }, []);

  useEffect(() => {
    if (users.length > 0) {
      applyFiltersAndSort();
    }
  }, [users, filters, sortConfig]);

  const fetchUsers = async () => {
    try {
      const response = await fetch(`${API_URL}users`, {
        method: 'GET',
        headers: { 'Content-Type': 'application/json' }
      });

      const result = await response.json();

      if (response.ok) {
        setUsers(result.users || []);
        setFilteredUsers(result.users || []);
      } else {
        setMessage({ text: result.error || 'Failed to fetch users', type: 'error' });
      }
    } catch (error) {
      setMessage({ text: 'Error: ' + error.message, type: 'error' });
    } finally {
      setLoading(false);
    }
  };

  const applyFiltersAndSort = () => {
    let filtered = [...users];

    Object.keys(filters).forEach(key => {
      if (filters[key]) {
        filtered = filtered.filter(user => {
          const value = user[key]?.toString().toLowerCase() || '';
          return value.includes(filters[key].toLowerCase());
        });
      }
    });

    if (sortConfig.key) {
      filtered.sort((a, b) => {
        let aVal = a[sortConfig.key] || '';
        let bVal = b[sortConfig.key] || '';

        if (typeof aVal === 'string') {
          aVal = aVal.toLowerCase();
          bVal = bVal.toLowerCase();
        }

        if (aVal < bVal) return sortConfig.direction === 'asc' ? -1 : 1;
        if (aVal > bVal) return sortConfig.direction === 'asc' ? 1 : -1;
        return 0;
      });
    }

    setFilteredUsers(filtered);
  };

  const handleSort = (key) => {
    setSortConfig(prev => ({
      key,
      direction: prev.key === key && prev.direction === 'asc' ? 'desc' : 'asc'
    }));
  };

  const handleFilterChange = (key, value) => {
    setFilters(prev => ({ ...prev, [key]: value }));
  };

  const clearFilters = () => {
    setFilters({
      firstName: '',
      lastName: '',
      email: '',
      country: ''
    });
    setSortConfig({ key: null, direction: 'asc' });
  };

  const getSortIcon = (key) => {
    if (sortConfig.key !== key) return '⇅';
    return sortConfig.direction === 'asc' ? '↑' : '↓';
  };

  return (
    <div className="dashboard-container">
      <div className="dashboard-content">
        <div className="dashboard-header">
          <button className="back-button" onClick={() => navigate('/')}>
            ← Back
          </button>
          <h2>User Dashboard</h2>
          <div></div>
        </div>

        {loading && <div className="loading">Loading users...</div>}

        {message.text && (
          <div className={`message ${message.type}`}>
            {message.text}
          </div>
        )}

        {!loading && filteredUsers.length > 0 && (
          <>
            <div className="filter-actions">
              <button className="clear-filter-btn" onClick={clearFilters}>
                Clear Filters
              </button>
            </div>

            <div className="users-table">
              <table>
                <thead>
                  <tr>
                    <th onClick={() => handleSort('firstName')}>
                      First Name {getSortIcon('firstName')}
                    </th>
                    <th onClick={() => handleSort('lastName')}>
                      Last Name {getSortIcon('lastName')}
                    </th>
                    <th onClick={() => handleSort('email')}>
                      Email {getSortIcon('email')}
                    </th>
                    <th onClick={() => handleSort('mobileNumber')}>
                      Mobile
                    </th>
                    <th onClick={() => handleSort('country')}>
                      Country {getSortIcon('country')}
                    </th>
                    <th onClick={() => handleSort('registrationDate')}>
                      Registration Date {getSortIcon('registrationDate')}
                    </th>
                  </tr>
                  <tr className="filter-row">
                    <th>
                      <input
                        type="text"
                        placeholder="Filter..."
                        value={filters.firstName}
                        onChange={(e) => handleFilterChange('firstName', e.target.value)}
                      />
                    </th>
                    <th>
                      <input
                        type="text"
                        placeholder="Filter..."
                        value={filters.lastName}
                        onChange={(e) => handleFilterChange('lastName', e.target.value)}
                      />
                    </th>
                    <th>
                      <input
                        type="text"
                        placeholder="Filter..."
                        value={filters.email}
                        onChange={(e) => handleFilterChange('email', e.target.value)}
                      />
                    </th>
                    <th></th>
                    <th>
                      <input
                        type="text"
                        placeholder="Filter..."
                        value={filters.country}
                        onChange={(e) => handleFilterChange('country', e.target.value)}
                      />
                    </th>
                    <th></th>
                  </tr>
                </thead>
                <tbody>
                  {filteredUsers.map((user, index) => (
                    <tr key={index}>
                      <td>{user.firstName}</td>
                      <td>{user.lastName}</td>
                      <td>{user.email}</td>
                      <td>{user.mobileNumber}</td>
                      <td>{user.country}</td>
                      <td>{new Date(user.registrationDate).toLocaleDateString()}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            <div className="user-count">
              Showing {filteredUsers.length} of {users.length} users
            </div>
          </>
        )}

        {!loading && filteredUsers.length === 0 && users.length > 0 && (
          <div className="no-users">
            <p>No users match the current filters</p>
            <button className="clear-filter-btn" onClick={clearFilters}>
              Clear Filters
            </button>
          </div>
        )}

        {!loading && users.length === 0 && (
          <div className="no-users">
            <p>No registered users found</p>
          </div>
        )}
      </div>
    </div>
  );
}

export default Dashboard;
