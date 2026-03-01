import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import './RegistrationForm.css';

const API_URL = process.env.REACT_APP_API_URL || '';

function RegistrationForm() {
  const navigate = useNavigate();
  const [formData, setFormData] = useState({
    salutation: '',
    firstName: '',
    lastName: '',
    dateOfBirth: new Date().toISOString().split('T')[0],
    email: '',
    password: '',
    confirmPassword: '',
    mobileNumber: '',
    permanentAddress: '',
    currentAddress: '',
    postcode: '',
    country: 'Australia'
  });
  const [file, setFile] = useState(null);
  const [message, setMessage] = useState({ text: '', type: '' });
  const [loading, setLoading] = useState(false);
  const [registrationSuccess, setRegistrationSuccess] = useState(false);

  const handleInputChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({ ...prev, [name]: value }));
  };

  const handlePhoneChange = (e) => {
    setFormData(prev => ({ ...prev, mobileNumber: e.target.value }));
  };

  const handleFileChange = (e) => {
    setFile(e.target.files[0]);
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setMessage({ text: '', type: '' });

    if (formData.password !== formData.confirmPassword) {
      setMessage({ text: 'Passwords do not match', type: 'error' });
      setLoading(false);
      return;
    }

    if (formData.password.length < 8) {
      setMessage({ text: 'Password must be at least 8 characters', type: 'error' });
      setLoading(false);
      return;
    }

    const submitData = async (base64File = null, fileName = null) => {
      try {
        const response = await fetch(API_URL, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            ...formData,
            file: base64File,
            fileName: fileName
          })
        });

        const result = await response.json();

        if (response.ok) {
          setRegistrationSuccess(true);
          setMessage({ text: 'Registration done Successfully. Please Click Go to Login Page to access the system', type: 'success' });
          handleClear();
        } else {
          setMessage({ text: result.error || 'Submission failed', type: 'error' });
        }
      } catch (error) {
        setMessage({ text: 'Submission failed: ' + error.message, type: 'error' });
      } finally {
        setLoading(false);
      }
    };

    if (file) {
      const reader = new FileReader();
      reader.onload = async (event) => {
        const base64File = event.target.result.split(',')[1];
        await submitData(base64File, file.name);
      };
      reader.readAsDataURL(file);
    } else {
      await submitData();
    }
  };

  const handleClear = () => {
    setFormData({
      salutation: '',
      firstName: '',
      lastName: '',
      dateOfBirth: new Date().toISOString().split('T')[0],
      email: '',
      password: '',
      confirmPassword: '',
      mobileNumber: '',
      permanentAddress: '',
      currentAddress: '',
      postcode: '',
      country: 'Australia'
    });
    setFile(null);
    setMessage({ text: '', type: '' });
    document.getElementById('registration-form').reset();
  };

  if (registrationSuccess) {
    return (
      <div className="container">
        <div className="form-wrapper success-wrapper">
          <h2>Registration Successful!</h2>
          <div className="success-message">
            <p>Registration done Successfully. Please Click Go to Login Page to access the system</p>
            <button className="login-button" onClick={() => navigate('/')}>
              Go to Login Page
            </button>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="container">
      <div className="form-wrapper">
        <h2>Registration Form</h2>
        <form id="registration-form" onSubmit={handleSubmit}>
          <div className="form-row">
            <div className="form-group">
              <label>Salutation</label>
              <select name="salutation" value={formData.salutation} onChange={handleInputChange}>
                <option value="">Select</option>
                <option value="Mr">Mr</option>
                <option value="Mrs">Mrs</option>
                <option value="Sir">Sir</option>
                <option value="Dr">Dr</option>
                <option value="Miss">Miss</option>
              </select>
            </div>
          </div>

          <div className="form-row">
            <div className="form-group">
              <label>First Name *</label>
              <input type="text" name="firstName" value={formData.firstName} onChange={handleInputChange} required />
            </div>
            <div className="form-group">
              <label>Last Name *</label>
              <input type="text" name="lastName" value={formData.lastName} onChange={handleInputChange} required />
            </div>
          </div>

          <div className="form-row">
            <div className="form-group">
              <label>Date of Birth *</label>
              <input type="date" name="dateOfBirth" value={formData.dateOfBirth} onChange={handleInputChange} required />
            </div>
            <div className="form-group">
              <label>Email *</label>
              <input type="email" name="email" value={formData.email} onChange={handleInputChange} required />
            </div>
          </div>

          <div className="form-row">
            <div className="form-group">
              <label>Password *</label>
              <input type="password" name="password" value={formData.password} onChange={handleInputChange} required minLength="8" />
            </div>
            <div className="form-group">
              <label>Confirm Password *</label>
              <input type="password" name="confirmPassword" value={formData.confirmPassword} onChange={handleInputChange} required minLength="8" />
            </div>
          </div>

          <div className="form-row">
            <div className="form-group">
              <label>Mobile Number *</label>
              <input 
                type="tel" 
                name="mobileNumber" 
                value={formData.mobileNumber} 
                onChange={handlePhoneChange}
                placeholder="+61 400 000 000"
                required 
              />
            </div>
          </div>

          <div className="form-row">
            <div className="form-group full-width">
              <label>Permanent Address *</label>
              <textarea name="permanentAddress" value={formData.permanentAddress} onChange={handleInputChange} required />
            </div>
          </div>

          <div className="form-row">
            <div className="form-group full-width">
              <label>Current Address *</label>
              <textarea name="currentAddress" value={formData.currentAddress} onChange={handleInputChange} required />
            </div>
          </div>

          <div className="form-row">
            <div className="form-group">
              <label>Postcode *</label>
              <input type="text" name="postcode" value={formData.postcode} onChange={handleInputChange} required />
            </div>
            <div className="form-group">
              <label>Country *</label>
              <select name="country" value={formData.country} onChange={handleInputChange} required>
                <option value="Australia">Australia</option>
                <option value="United States">United States</option>
                <option value="United Kingdom">United Kingdom</option>
                <option value="Canada">Canada</option>
                <option value="India">India</option>
                <option value="New Zealand">New Zealand</option>
                <option value="Singapore">Singapore</option>
              </select>
            </div>
          </div>

          <div className="form-row">
            <div className="form-group full-width">
              <label>Upload File (Image/PDF)</label>
              <input type="file" accept="image/*,.pdf" onChange={handleFileChange} />
            </div>
          </div>

          <button type="submit" disabled={loading}>
            {loading ? 'Submitting...' : 'Submit'}
          </button>

          <div className="form-actions">
            <button type="button" className="clear-button" onClick={handleClear}>
              Clear
            </button>
            <button type="button" className="cancel-button" onClick={() => navigate('/')}>
              Cancel
            </button>
          </div>

          {message.text && (
            <div className={`message ${message.type}`}>
              {message.text}
            </div>
          )}
        </form>
      </div>
    </div>
  );
}

export default RegistrationForm;
