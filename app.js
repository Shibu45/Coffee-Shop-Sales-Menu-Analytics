// Coffee Shop Sales & Menu Analytics - Interactive JavaScript Application

document.addEventListener('DOMContentLoaded', () => {

  // --- DATA SOURCES (Derived from SQL Execution) ---

  const topRevenueItems = [
    { name: 'Iced Caramel Latte', category: 'Beverage', units: 112, revenue: 616.00 },
    { name: 'Avocado Toast', category: 'Snacks', units: 63, revenue: 535.50 },
    { name: 'Cold Brew Coffee', category: 'Beverage', units: 93, revenue: 441.75 },
    { name: 'Butter Croissant', category: 'Bakery', units: 94, revenue: 352.50 },
    { name: 'Artisan Cheese Panini', category: 'Snacks', units: 38, revenue: 285.00 }
  ];

  const q1Data = [
    { rank: 1, id: 1, name: 'Iced Caramel Latte', category: 'Beverage', units: 112, revenue: 616.00 },
    { rank: 2, id: 7, name: 'Butter Croissant', category: 'Bakery', units: 94, revenue: 352.50 },
    { rank: 3, id: 3, name: 'Cold Brew Coffee', category: 'Beverage', units: 93, revenue: 441.75 }
  ];

  const q2Data = [
    { category: 'Beverage', units: 243, revenue: 1226.00, pct: 46.04 },
    { category: 'Snacks', units: 101, revenue: 813.50, pct: 30.55 },
    { category: 'Bakery', units: 160, revenue: 623.50, pct: 23.41 }
  ];

  const q3Data = [
    { rank: 1, day: 'Saturday', orders: 15, units: 125, revenue: 672.50, aov: 44.83 },
    { rank: 2, day: 'Friday', orders: 16, units: 107, revenue: 576.00, aov: 36.00 },
    { rank: 3, day: 'Sunday', orders: 12, units: 70, revenue: 384.00, aov: 32.00 },
    { rank: 4, day: 'Thursday', orders: 12, units: 64, revenue: 352.75, aov: 29.40 },
    { rank: 5, day: 'Wednesday', orders: 12, units: 55, revenue: 265.25, aov: 22.10 },
    { rank: 6, day: 'Tuesday', orders: 12, units: 43, revenue: 216.75, aov: 18.06 },
    { rank: 7, day: 'Monday', orders: 12, units: 40, revenue: 195.75, aov: 16.31 }
  ];

  const q4Data = [
    { id: 13, name: 'Veggie Pretzel Bites', category: 'Snacks', price: 4.50, units: 0, revenue: 0.00, status: 'Critically Low (0 Sales)', statusClass: 'status-danger' },
    { id: 6, name: 'Herbal Chamomile Tea', category: 'Beverage', price: 3.50, units: 1, revenue: 3.50, status: 'Underperforming (1 Sale)', statusClass: 'status-warning' },
    { id: 10, name: 'Matcha Cookie', category: 'Bakery', price: 3.00, units: 2, revenue: 6.00, status: 'Underperforming (2 Sales)', statusClass: 'status-warning' }
  ];

  // --- INITIALIZE TABLES ---

  function renderTables() {
    // Q1 Table
    const tbodyQ1 = document.querySelector('#table-q1 tbody');
    if (tbodyQ1) {
      tbodyQ1.innerHTML = q1Data.map(item => `
        <tr>
          <td><span class="badge badge-accent">#${item.rank}</span></td>
          <td><code>${item.id}</code></td>
          <td><strong>${item.name}</strong></td>
          <td>${item.category}</td>
          <td><strong>${item.units}</strong></td>
          <td class="text-gold"><strong>$${item.revenue.toFixed(2)}</strong></td>
        </tr>
      `).join('');
    }

    // Q2 Table
    const tbodyQ2 = document.querySelector('#table-q2 tbody');
    if (tbodyQ2) {
      tbodyQ2.innerHTML = q2Data.map(item => `
        <tr>
          <td><strong>${item.category}</strong></td>
          <td>${item.units} units</td>
          <td class="text-gold"><strong>$${item.revenue.toFixed(2)}</strong></td>
          <td><span class="badge badge-success">${item.pct}%</span></td>
        </tr>
      `).join('') + `
        <tr style="background: rgba(255, 255, 255, 0.05); font-weight: bold;">
          <td>Total Overall</td>
          <td>504 units</td>
          <td class="text-gold">$2,663.00</td>
          <td>100.0%</td>
        </tr>
      `;
    }

    // Q3 Table
    const tbodyQ3 = document.querySelector('#table-q3 tbody');
    if (tbodyQ3) {
      tbodyQ3.innerHTML = q3Data.map(item => `
        <tr>
          <td><span class="badge badge-accent">#${item.rank}</span></td>
          <td><strong>${item.day}</strong></td>
          <td>${item.orders} orders</td>
          <td>${item.units} items</td>
          <td class="text-gold"><strong>$${item.revenue.toFixed(2)}</strong></td>
          <td>$${item.aov.toFixed(2)}</td>
        </tr>
      `).join('');
    }

    // Q4 Table
    const tbodyQ4 = document.querySelector('#table-q4 tbody');
    if (tbodyQ4) {
      tbodyQ4.innerHTML = q4Data.map(item => `
        <tr>
          <td><code>${item.id}</code></td>
          <td><strong>${item.name}</strong></td>
          <td>${item.category}</td>
          <td>$${item.price.toFixed(2)}</td>
          <td><strong class="${item.units === 0 ? 'text-red' : ''}">${item.units} units</strong></td>
          <td>$${item.revenue.toFixed(2)}</td>
          <td><span class="status-badge ${item.statusClass}">${item.status}</span></td>
        </tr>
      `).join('');
    }
  }

  // --- INITIALIZE CHARTS ---

  function initCharts() {
    // 1. Top Items Revenue Bar Chart
    const ctxTop = document.getElementById('topItemsChart')?.getContext('2d');
    if (ctxTop) {
      new Chart(ctxTop, {
        type: 'bar',
        data: {
          labels: topRevenueItems.map(i => i.name),
          datasets: [{
            label: 'Total Revenue ($)',
            data: topRevenueItems.map(i => i.revenue),
            backgroundColor: [
              '#6366F1', '#8B5CF6', '#3B82F6', '#10B981', '#F59E0B'
            ],
            borderRadius: 8,
            borderWidth: 0
          }]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          plugins: {
            legend: { display: false },
            tooltip: {
              callbacks: {
                label: (ctx) => ` Revenue: $${ctx.raw.toFixed(2)}`
              }
            }
          },
          scales: {
            x: {
              ticks: { color: '#9CA3AF', font: { family: 'Outfit', size: 12 } },
              grid: { display: false }
            },
            y: {
              ticks: { 
                color: '#9CA3AF', 
                font: { family: 'Outfit', size: 12 },
                callback: (val) => '$' + val 
              },
              grid: { color: 'rgba(255, 255, 255, 0.06)' }
            }
          }
        }
      });
    }

    // 2. Category Share Donut Chart
    const ctxCat = document.getElementById('categoryChart')?.getContext('2d');
    if (ctxCat) {
      new Chart(ctxCat, {
        type: 'doughnut',
        data: {
          labels: q2Data.map(c => c.category),
          datasets: [{
            data: q2Data.map(c => c.revenue),
            backgroundColor: ['#6366F1', '#F59E0B', '#10B981'],
            borderWidth: 2,
            borderColor: '#0B0F19'
          }]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          plugins: {
            legend: {
              position: 'bottom',
              labels: { color: '#F3F4F6', font: { family: 'Outfit', size: 13 }, padding: 16 }
            },
            tooltip: {
              callbacks: {
                label: (ctx) => ` ${ctx.label}: $${ctx.raw.toFixed(2)} (${q2Data[ctx.dataIndex].pct}%)`
              }
            }
          },
          cutout: '65%'
        }
      });
    }

    // 3. Busiest Days Combo Chart
    const ctxDays = document.getElementById('busiestDaysChart')?.getContext('2d');
    if (ctxDays) {
      // Days sorted chronologically for chart display
      const chronoDays = [
        q3Data.find(d => d.day === 'Monday'),
        q3Data.find(d => d.day === 'Tuesday'),
        q3Data.find(d => d.day === 'Wednesday'),
        q3Data.find(d => d.day === 'Thursday'),
        q3Data.find(d => d.day === 'Friday'),
        q3Data.find(d => d.day === 'Saturday'),
        q3Data.find(d => d.day === 'Sunday')
      ];

      new Chart(ctxDays, {
        type: 'bar',
        data: {
          labels: chronoDays.map(d => d.day),
          datasets: [
            {
              label: 'Daily Revenue ($)',
              data: chronoDays.map(d => d.revenue),
              backgroundColor: 'rgba(99, 102, 241, 0.85)',
              borderRadius: 6,
              yAxisID: 'y'
            },
            {
              label: 'Items Sold',
              data: chronoDays.map(d => d.units),
              type: 'line',
              borderColor: '#F59E0B',
              backgroundColor: '#F59E0B',
              borderWidth: 3,
              pointRadius: 5,
              yAxisID: 'y1'
            }
          ]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          plugins: {
            legend: {
              labels: { color: '#F3F4F6', font: { family: 'Outfit', size: 12 } }
            }
          },
          scales: {
            x: {
              ticks: { color: '#9CA3AF', font: { family: 'Outfit' } },
              grid: { display: false }
            },
            y: {
              position: 'left',
              ticks: { color: '#9CA3AF', callback: (val) => '$' + val },
              grid: { color: 'rgba(255, 255, 255, 0.06)' }
            },
            y1: {
              position: 'right',
              ticks: { color: '#F59E0B' },
              grid: { display: false }
            }
          }
        }
      });
    }
  }

  // --- TAB NAVIGATION SWITCHER ---

  function initTabs() {
    const tabButtons = document.querySelectorAll('.tab-btn');
    const tabPanes = document.querySelectorAll('.tab-pane');

    tabButtons.forEach(btn => {
      btn.addEventListener('click', () => {
        const targetTab = btn.getAttribute('data-tab');

        tabButtons.forEach(b => b.classList.remove('active'));
        tabPanes.forEach(p => p.classList.remove('active'));

        btn.classList.add('active');
        const activePane = document.getElementById(`pane-${targetTab}`);
        if (activePane) {
          activePane.classList.add('active');
        }
      });
    });
  }

  // Run initialization
  renderTables();
  initCharts();
  initTabs();

});
