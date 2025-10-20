// Format like: AM 11:55  /  MAR. 23 2020
function formatVhsTimestamp(date) {
  const months = [
    'JAN.', 'FEB.', 'MAR.', 'APR.', 'MAY.', 'JUN.',
    'JUL.', 'AUG.', 'SEP.', 'OCT.', 'NOV.', 'DEC.'
  ];

  const hours24 = date.getHours();
  const isAM = hours24 < 12;
  const hours12 = hours24 % 12 === 0 ? 12 : hours24 % 12;
  const minutes = String(date.getMinutes()).padStart(2, '0');
  const ampm = isAM ? 'AM' : 'PM';

  const timeLine = `${ampm} ${String(hours12).padStart(2, '0')}:${minutes}`;
  const month = months[date.getMonth()];
  const day = String(date.getDate()).padStart(2, '0');
  const year = date.getFullYear();
  const dateLine = `${month} ${day} ${year}`;

  return { timeLine, dateLine };
}

function updateAllTimestamps() {
  const now = new Date();
  const { timeLine, dateLine } = formatVhsTimestamp(now);

  document.querySelectorAll('.timestamp').forEach(ts => {
    const t1 = ts.querySelector('.timestamp-time');
    const t2 = ts.querySelector('.timestamp-date');
    if (t1) t1.textContent = timeLine;
    if (t2) t2.textContent = dateLine;
  });
}

// Add an extra decorative layer that appears on hover
function injectGlitchLayers() {
  document.querySelectorAll('.vhs-card').forEach(card => {
    const stripes = document.createElement('div');
    stripes.className = 'glitch-stripes';
    card.appendChild(stripes);
  });
}

injectGlitchLayers();
updateAllTimestamps();
setInterval(updateAllTimestamps, 1000);
