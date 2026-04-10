export function initDashboard() {
  const uploadZone = document.getElementById('upload-zone');
  const fileInput = document.getElementById('file-input');
  const dropzoneState = document.getElementById('dropzone-state');
  const imgPreviewContainer = document.getElementById('image-preview-container');
  const scanningOverlay = document.getElementById('scanning-overlay');
  const btnAnalyze = document.getElementById('btn-analyze');
  
  const statusBadge = document.getElementById('status-badge');
  const resultsDisplay = document.getElementById('results-display');
  const resultsPlaceholder = document.getElementById('results-placeholder');
  
  const riskCirclePath = document.getElementById('risk-circle-path');
  const riskPercentage = document.getElementById('risk-percentage');
  const conditionValue = document.getElementById('condition-value');
  const conditionDesc = document.getElementById('condition-desc');
  const riskDesc = document.getElementById('risk-desc');
  const listPrecautions = document.getElementById('list-precautions');
  const listActions = document.getElementById('list-actions');
  const btnReport = document.getElementById('btn-report');
  
  // New Patient Inputs
  const patientNameInput = document.getElementById('patient-name-input');
  const patientAgeInput = document.getElementById('patient-age-input');
  const patientMobileInput = document.getElementById('patient-mobile-input');
  
  // Display Elements in Report
  const displayPatientName = document.getElementById('display-patient-name');
  const displayPatientAge = document.getElementById('display-patient-age');
  const displayPatientMobile = document.getElementById('display-patient-mobile');
  const displayPatientId = document.getElementById('display-patient-id');
  const displayScanDate = document.getElementById('display-scan-date');
  const saveStatus = document.getElementById('save-status');
  const linkToHistory = document.getElementById('link-to-history');
  
  if (linkToHistory) {
    linkToHistory.addEventListener('click', (e) => {
      e.preventDefault();
      const navPatients = document.getElementById('nav-patients');
      if (navPatients) navPatients.click();
    });
  }
  
  // Drag & Drop Handlers
  uploadZone.addEventListener('click', () => fileInput.click());
  
  uploadZone.addEventListener('dragover', (e) => {
    e.preventDefault();
    uploadZone.style.borderColor = 'var(--accent-teal)';
    uploadZone.style.background = 'rgba(20, 184, 166, 0.1)';
  });

  uploadZone.addEventListener('dragleave', () => {
    uploadZone.style.borderColor = 'rgb(51, 65, 85)';
    uploadZone.style.background = 'rgba(15, 23, 42, 0.4)';
  });

  uploadZone.addEventListener('drop', (e) => {
    e.preventDefault();
    uploadZone.style.borderColor = 'rgb(51, 65, 85)';
    uploadZone.style.background = 'rgba(15, 23, 42, 0.4)';
    if (e.dataTransfer.files.length) {
      handleFile(e.dataTransfer.files[0]);
    }
  });

  fileInput.addEventListener('change', () => {
    if (fileInput.files.length) {
      handleFile(fileInput.files[0]);
    }
  });

  function handleFile(file) {
    if (!file.type.startsWith('image/')) return;
    
    // reset UI
    resultsDisplay.classList.add('hidden');
    resultsPlaceholder.classList.remove('hidden');
    statusBadge.textContent = 'Image Loaded';
    statusBadge.className = 'badge';
    
    // Show Preview
    const reader = new FileReader();
    reader.onload = (e) => {
      dropzoneState.classList.add('hidden');
      imgPreviewContainer.classList.remove('hidden');
      imgPreviewContainer.style.backgroundImage = `url(${e.target.result})`;
      btnAnalyze.disabled = false;
    };
    reader.readAsDataURL(file);
  }

  // API Analysis
  btnAnalyze.addEventListener('click', async () => {
    if (!fileInput.files.length) return;
    const file = fileInput.files[0];
    
    // Validate inputs
    const pName = patientNameInput.value.trim();
    const pAge = patientAgeInput.value.trim();
    const pMobile = patientMobileInput.value.trim();
    
    if (!pName || !pAge || !pMobile) {
      alert("Please fill in all patient details (Name, Age, and Mobile) before starting the analysis.");
      return;
    }

    const formData = new FormData();
    formData.append('photo', file);
    formData.append('patientName', pName);
    formData.append('patientAge', pAge);
    formData.append('patientMobile', pMobile);

    window.isAnalyzing = true;

    btnAnalyze.disabled = true;
    btnAnalyze.textContent = 'Analyzing...';
    
    // Start scanning animation
    scanningOverlay.classList.remove('hidden');
    statusBadge.textContent = 'Analyzing...';
    statusBadge.className = 'badge warning';
    
    try {
      const response = await fetch('http://localhost:8000/api/analyze', {
        method: 'POST',
        body: formData
      });
      const data = await response.json();
      
      scanningOverlay.classList.add('hidden');
      btnAnalyze.textContent = 'Start AI Analysis';
      
      if (data.success) {
        resultsPlaceholder.classList.add('hidden');
        resultsDisplay.classList.remove('hidden');
        resultsDisplay.parentElement.dataset.date = new Date().toLocaleDateString();
        
        // Populate Patient Details in Report
        displayPatientName.textContent = data.patient.name;
        displayPatientAge.textContent = data.patient.age;
        displayPatientMobile.textContent = data.patient.mobile;
        displayPatientId.textContent = `ID: ${data.patient.id}`;
        displayScanDate.textContent = `Date: ${new Date().toLocaleDateString()}`;
        saveStatus.classList.remove('hidden');
        
        conditionValue.textContent = data.condition;
        conditionDesc.textContent = data.message;
        riskDesc.textContent = data.risk_description;
        
        // Populate reasoning details
        const reasonTitle = document.getElementById('reason-title');
        const reasonDetails = document.getElementById('reason-details');
        if (reasonTitle) reasonTitle.textContent = data.reason_title || "Analysis Reasoning";
        if (reasonDetails) {
          reasonDetails.innerHTML = '';
          if (data.reason_details && Array.isArray(data.reason_details)) {
            data.reason_details.forEach(detail => {
              const li = document.createElement('li');
              li.textContent = detail;
              reasonDetails.appendChild(li);
            });
          }
        }
        
        // Clear and populate precautions
        listPrecautions.innerHTML = '';
        data.precautions.forEach(text => {
          const li = document.createElement('li');
          li.textContent = text;
          listPrecautions.appendChild(li);
        });
        
        // Clear and populate actions
        listActions.innerHTML = '';
        data.actions.forEach(text => {
          const li = document.createElement('li');
          li.textContent = text;
          listActions.appendChild(li);
        });
        
        if (data.prediction === 1) { // Pneumonia
          statusBadge.textContent = 'High Risk Detected';
          statusBadge.className = 'badge danger';
          conditionValue.className = 'value critical';
          riskDesc.style.color = 'var(--accent-danger)';
        } else {
          statusBadge.textContent = 'Clear Diagnosis';
          statusBadge.className = 'badge success';
          conditionValue.className = 'value normal';
          riskDesc.style.color = 'var(--accent-success)';
        }
        
        // Animate Pie Chart
        animateValue(riskPercentage, 0, data.risk, 1500);
        riskCirclePath.style.strokeDasharray = `${data.risk}, 100`;
      } else {
        alert("Error: " + data.error);
        statusBadge.textContent = 'Analysis Failed';
        statusBadge.className = 'badge warning';
        btnAnalyze.disabled = false;
      }
    } catch (err) {
      console.error(err);
      scanningOverlay.classList.add('hidden');
      btnAnalyze.textContent = 'Start AI Analysis';
      btnAnalyze.disabled = false;
      statusBadge.textContent = 'Network Error';
      statusBadge.className = 'badge warning';
      alert('Failed to connect to the analysis server. Make sure the Flask backend is running on port 8000.');
    } finally {
      window.isAnalyzing = false;
    }
  });

  // Handle PDF Generation
  btnReport.addEventListener('click', () => {
    window.print();
  });

  // Number animation util
  function animateValue(obj, start, end, duration) {
    let startTimestamp = null;
    const step = (timestamp) => {
      if (!startTimestamp) startTimestamp = timestamp;
      const progress = Math.min((timestamp - startTimestamp) / duration, 1);
      obj.innerHTML = Math.floor(progress * (end - start) + start) + '%';
      if (progress < 1) {
        window.requestAnimationFrame(step);
      }
    };
    window.requestAnimationFrame(step);
  }
}
