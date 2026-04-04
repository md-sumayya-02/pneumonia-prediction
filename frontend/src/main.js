import { initDashboard } from './dashboard.js';
import { initPatients, refreshPatientsTable } from './patients.js';

document.addEventListener('DOMContentLoaded', () => {
  const navDashboard = document.getElementById('nav-dashboard');
  const navPatients = document.getElementById('nav-patients');
  const viewDashboard = document.getElementById('view-dashboard');
  const viewPatients = document.getElementById('view-patients');
  const pageTitle = document.getElementById('page-title');

  // Initialize components ONCE
  initDashboard();
  initPatients();

  function switchView(viewName) {
    if (viewName === 'dashboard') {
      viewDashboard.classList.remove('hidden');
      viewPatients.classList.add('hidden');
      pageTitle.textContent = 'Detection Dashboard';
      navDashboard.classList.add('active');
      navPatients.classList.remove('active');
    } else if (viewName === 'patients') {
      viewPatients.classList.remove('hidden');
      viewDashboard.classList.add('hidden');
      pageTitle.textContent = 'Patients Data';
      navPatients.classList.add('active');
      navDashboard.classList.remove('active');
      
      // Refresh the table every time we visit
      refreshPatientsTable();
    }
  }

  // Event Listeners
  navDashboard.addEventListener('click', (e) => {
    e.preventDefault();
    if (window.isAnalyzing && !navDashboard.classList.contains('active')) {
      alert("Please wait for the AI analysis to complete before leaving the dashboard.");
      return;
    }
    switchView('dashboard');
  });

  navPatients.addEventListener('click', (e) => {
    e.preventDefault();
    if (window.isAnalyzing) {
      alert("Please wait for the AI analysis to complete before viewing patient data.");
      return;
    }
    switchView('patients');
  });

  // Default View
  switchView('dashboard');
});
