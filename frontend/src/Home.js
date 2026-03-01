import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import './Home.css';

const API_URL = process.env.REACT_APP_API_URL || '';

function Home() {
  const navigate = useNavigate();
  const [users, setUsers] = useState([]);
  const [filteredUsers, setFilteredUsers] = useState([]);
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState({ text: '', type: '' });
  const [showTable, setShowTable] = useState(false);
  const [userInfo, setUserInfo] = useState({ firstName: '', lastName: '', email: '' });
  const [sortConfig, setSortConfig] = useState({ key: null, direction: 'asc' });
  const [filters, setFilters] = useState({
    firstName: '',
    lastName: '',
    email: '',
    mobileNumber: '',
    country: '',
    dateOfBirth: ''
  });
  const [editingUser, setEditingUser] = useState(null);
  const [editForm, setEditForm] = useState({});

  useEffect(() => {
    const storedUserInfo = localStorage.getItem('userInfo');
    if (storedUserInfo) {
      setUserInfo(JSON.parse(storedUserInfo));
    }
    fetchAllUsers();
  }, []);

  useEffect(() => {
    if (users.length > 0) {
      applyFiltersAndSort();
    }
  }, [users, filters, sortConfig]);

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

  const getSortIcon = (key) => {
    if (sortConfig.key !== key) return '⇅';
    return sortConfig.direction === 'asc' ? '↑' : '↓';
  };

  const handleDownload = async (uploadedFileLocation) => {
    try {
      const response = await fetch(`${API_URL}getPresignedUrl?s3Url=${encodeURIComponent(uploadedFileLocation)}`);
      const result = await response.json();
      
      if (response.ok && result.url) {
        const a = document.createElement('a');
        a.href = result.url;
        a.download = uploadedFileLocation.split('/').pop();
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
      } else {
        setMessage({ text: 'Error downloading file', type: 'error' });
      }
    } catch (error) {
      setMessage({ text: 'Error downloading file', type: 'error' });
    }
  };

  const handleEdit = (user) => {
    setEditingUser(user.id);
    setEditForm({
      firstName: user.firstName,
      lastName: user.lastName,
      mobileNumber: user.mobileNumber,
      country: user.country,
      dateOfBirth: user.dateOfBirth || ''
    });
  };

  const handleCancelEdit = () => {
    setEditingUser(null);
    setEditForm({});
  };

  const handleSaveEdit = async (user) => {
    try {
      const response = await fetch(`${API_URL}updateUser`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          id: user.id,
          email: user.email,
          ...editForm
        })
      });

      const result = await response.json();

      if (response.ok) {
        const updatedUsers = users.map(u => 
          u.id === user.id ? { ...u, ...editForm } : u
        );
        setUsers(updatedUsers);
        setEditingUser(null);
        setEditForm({});
        setMessage({ text: 'User updated successfully!', type: 'success' });
        setTimeout(() => setMessage({ text: '', type: '' }), 5000);
      } else {
        setMessage({ text: result.error || 'Failed to update user', type: 'error' });
        setTimeout(() => setMessage({ text: '', type: '' }), 5000);
      }
    } catch (error) {
      setMessage({ text: 'Error: ' + error.message, type: 'error' });
      setTimeout(() => setMessage({ text: '', type: '' }), 5000);
    }
  };

  const handleDelete = async (user) => {
    if (!window.confirm(`Are you sure you want to delete ${user.firstName} ${user.lastName}?`)) {
      return;
    }

    try {
      const response = await fetch(`${API_URL}deleteUser`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ id: user.id, email: user.email })
      });

      const result = await response.json();

      if (response.ok) {
        setUsers(users.filter(u => u.id !== user.id));
        setMessage({ text: 'User deleted successfully!', type: 'success' });
        setTimeout(() => setMessage({ text: '', type: '' }), 5000);
      } else {
        setMessage({ text: result.error || 'Failed to delete user', type: 'error' });
        setTimeout(() => setMessage({ text: '', type: '' }), 5000);
      }
    } catch (error) {
      setMessage({ text: 'Error: ' + error.message, type: 'error' });
      setTimeout(() => setMessage({ text: '', type: '' }), 5000);
    }
  };

  const fetchAllUsers = async () => {
    setLoading(true);
    setMessage({ text: '', type: '' });

    try {
      const response = await fetch(`${API_URL}fetchAllUsers`, {
        method: 'GET',
        headers: { 'Content-Type': 'application/json' }
      });

      const result = await response.json();

      if (response.ok) {
        setUsers(result.users || []);
        setFilteredUsers(result.users || []);
        setShowTable(true);
      } else {
        setMessage({ text: result.error || 'Failed to fetch users', type: 'error' });
      }
    } catch (error) {
      setMessage({ text: 'Error: ' + error.message, type: 'error' });
    } finally {
      setLoading(false);
    }
  };

  const handleLogout = () => {
    localStorage.clear();
    navigate('/');
  };

  return (
    <div className="home-container">
      <div className="user-info">
        <div className="user-name">{userInfo.firstName} {userInfo.lastName}</div>
        <div className="user-email">{userInfo.email}</div>
      </div>

      <div className="logout-container">
        <button className="logout-icon" onClick={handleLogout} title="Logout">
          ⎋
        </button>
      </div>

      <div className="home-content">
        <h2 className="welcome-title">Welcome to Registration Portal</h2>

        {message.text && (
          <div className={`message ${message.type}`}>
            {message.text}
          </div>
        )}

        {showTable && filteredUsers.length > 0 && (
          <div className="users-table">
            <h3>Registered Users</h3>
            <table>
              <thead>
                <tr>
                  <th onClick={() => handleSort('firstName')}>First Name {getSortIcon('firstName')}</th>
                  <th onClick={() => handleSort('lastName')}>Last Name {getSortIcon('lastName')}</th>
                  <th onClick={() => handleSort('email')}>Email {getSortIcon('email')}</th>
                  <th onClick={() => handleSort('mobileNumber')}>Mobile {getSortIcon('mobileNumber')}</th>
                  <th onClick={() => handleSort('country')}>Country {getSortIcon('country')}</th>
                  <th onClick={() => handleSort('dateOfBirth')}>Date of Birth {getSortIcon('dateOfBirth')}</th>
                  <th>Attachment</th>
                  <th onClick={() => handleSort('registrationDate')}>Registration Date {getSortIcon('registrationDate')}</th>
                  <th>Action</th>
                </tr>
                <tr className="filter-row">
                  <th><input type="text" placeholder="Filter..." value={filters.firstName} onChange={(e) => handleFilterChange('firstName', e.target.value)} /></th>
                  <th><input type="text" placeholder="Filter..." value={filters.lastName} onChange={(e) => handleFilterChange('lastName', e.target.value)} /></th>
                  <th><input type="text" placeholder="Filter..." value={filters.email} onChange={(e) => handleFilterChange('email', e.target.value)} /></th>
                  <th><input type="text" placeholder="Filter..." value={filters.mobileNumber} onChange={(e) => handleFilterChange('mobileNumber', e.target.value)} /></th>
                  <th><input type="text" placeholder="Filter..." value={filters.country} onChange={(e) => handleFilterChange('country', e.target.value)} /></th>
                  <th><input type="text" placeholder="Filter..." value={filters.dateOfBirth} onChange={(e) => handleFilterChange('dateOfBirth', e.target.value)} /></th>
                  <th></th>
                  <th></th>
                  <th></th>
                </tr>
              </thead>
              <tbody>
                {filteredUsers.map((user, index) => (
                  <tr key={index}>
                    <td>
                      {editingUser === user.id ? (
                        <input type="text" value={editForm.firstName} onChange={(e) => setEditForm({...editForm, firstName: e.target.value})} />
                      ) : user.firstName}
                    </td>
                    <td>
                      {editingUser === user.id ? (
                        <input type="text" value={editForm.lastName} onChange={(e) => setEditForm({...editForm, lastName: e.target.value})} />
                      ) : user.lastName}
                    </td>
                    <td>{user.email}</td>
                    <td>
                      {editingUser === user.id ? (
                        <input type="text" value={editForm.mobileNumber} onChange={(e) => setEditForm({...editForm, mobileNumber: e.target.value})} />
                      ) : user.mobileNumber}
                    </td>
                    <td>
                      {editingUser === user.id ? (
                        <input type="text" value={editForm.country} onChange={(e) => setEditForm({...editForm, country: e.target.value})} />
                      ) : user.country}
                    </td>
                    <td>
                      {editingUser === user.id ? (
                        <input type="date" value={editForm.dateOfBirth} onChange={(e) => setEditForm({...editForm, dateOfBirth: e.target.value})} />
                      ) : (user.dateOfBirth || 'N/A')}
                    </td>
                    <td>
                      {user.uploadedFileLocation && (
                        <span className="attachment-icon" onClick={() => handleDownload(user.uploadedFileLocation)} title="Download attachment">
                          📎
                        </span>
                      )}
                    </td>
                    <td>{new Date(user.registrationDate).toLocaleDateString()}</td>
                    <td>
                      {editingUser === user.id ? (
                        <>
                          <button className="save-btn" onClick={() => handleSaveEdit(user)}>Save</button>
                          <button className="cancel-btn" onClick={handleCancelEdit}>Cancel</button>
                        </>
                      ) : (
                        <>
                          <button className="edit-btn" onClick={() => handleEdit(user)}>Edit</button>
                          {user.email !== userInfo.email && (
                            <button className="delete-btn" onClick={() => handleDelete(user)}>Delete</button>
                          )}
                        </>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}

        {showTable && filteredUsers.length === 0 && (
          <div className="no-users">
            <p>No users match the filters</p>
          </div>
        )}
      </div>
    </div>
  );
}

export default Home;
