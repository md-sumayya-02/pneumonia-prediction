let allPatients = [];

export async function refreshPatientsTable() {
  const tableBody = document.getElementById('patients-table-body');
  try {
    const response = await fetch('http://localhost:8080/api/patients');
    const data = await response.json();
    allPatients = data;
    renderTable(allPatients, tableBody);
  } catch (err) {
    console.error('Failed to fetch patients:', err);
  }
}

function renderTable(data, tableBody) {
  if (!tableBody) return;
  tableBody.innerHTML = '';
  
  if (data.length === 0) {
    tableBody.innerHTML = '<tr><td colspan="7" style="text-align:center; padding: 2rem; color: var(--text-muted);">No scans found. Start an analysis on the dashboard to begin.</td></tr>';
    return;
  }

  data.forEach(p => {
    const tr = document.createElement('tr');
    tr.className = 'fade-in';
    tr.innerHTML = `
      <td><span class="text-xs text-muted">${p.id}</span></td>
      <td><strong>${p.name}</strong></td>
      <td>${p.age}</td>
      <td>${p.mobile}</td>
      <td>${p.date}</td>
      <td><span class="badge ${p.status || 'warning'}">${p.risk || 'N/A'}</span></td>
      <td>
        <button class="btn btn-outline view-scan-btn" data-image="${p.image}" data-name="${p.name}" style="padding: 6px 10px; font-size: 0.8rem;">View Scan</button>
      </td>
    `;
    tableBody.appendChild(tr);
  });

  // Attach modal events for view scan
  document.querySelectorAll('.view-scan-btn').forEach(btn => {
    btn.addEventListener('click', (e) => {
      const name = e.currentTarget.getAttribute('data-name');
      const img = e.currentTarget.getAttribute('data-image');
      openScanModal(name, img);
    });
  });
}

// --- Scan Modal Logic ---
function openScanModal(patientName, imageName) {
  const scanModal = document.getElementById('scan-modal');
  const scanModalTitle = document.getElementById('modal-title');
  const scanModalImg = scanModal ? scanModal.querySelector('.modal-img') : null;
  
  if (!scanModal) return;
  scanModalTitle.textContent = patientName + "'s Scan";
  if (scanModalImg && imageName) {
    scanModalImg.src = `http://localhost:8080/static/images/${imageName}`;
  }
  scanModal.classList.remove('hidden');
}

export function initPatients() {
  const searchInput = document.getElementById('patient-search');
  const tableBody = document.getElementById('patients-table-body');
  const closeScanModal = document.getElementById('close-modal');
  const scanModal = document.getElementById('scan-modal');

  if (closeScanModal && scanModal) {
    closeScanModal.addEventListener('click', () => {
      scanModal.classList.add('hidden');
    });
  }

  // Simple search filter
  if (searchInput) {
    searchInput.addEventListener('input', (e) => {
      const term = e.target.value.toLowerCase();
      const filtered = allPatients.filter(p => 
        p.name.toLowerCase().includes(term) || 
        p.id.toLowerCase().includes(term) ||
        (p.mobile && p.mobile.includes(term))
      );
      renderTable(filtered, tableBody);
    });
  }

  // Initial load
  refreshPatientsTable();
}
