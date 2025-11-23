// Windy map initialization
const options = {
  key: 'x1PZYs950IBWv2zNFKUElc2IcN0sbfyl', // Your Windy API Key
  verbose: false,
  lat: 10,
  lon: 81.8262,
  zoom: 5,
};

windyInit(options, windyAPI => {
  const { map } = windyAPI;

  document.getElementById("map-button").addEventListener("click", () => {
      const lat = parseFloat(document.getElementById("f1").value);
      const lng = parseFloat(document.getElementById("f2").value);

      if (isNaN(lat) || isNaN(lng)) {
          alert("Please enter valid numeric coordinates.");
          return;
      }

      map.panTo(new L.LatLng(lat, lng));
      L.popup()
          .setLatLng([lat, lng])
          .setContent(`Latitude: ${lat}  Longitude: ${lng}`)
          .openOn(map);
  });
});

// Bootstrap toast display
function showToast() {
  const toastEl = document.getElementById('liveToast');
  if (toastEl) {
      const toast = new bootstrap.Toast(toastEl);
      toast.show();
  }
}

// Make It Rain Animation
const makeItRain = r => {
  if (r === 1) return;

  showToast();
  document.querySelectorAll('.rain').forEach(el => el.innerHTML = '');

  let increment = 0;
  let drops = "";
  let backDrops = "";

  while (increment < r) {
      const randoHundo = Math.floor(Math.random() * 98) + 1;
      const randoFiver = Math.floor(Math.random() * 4) + 2;

      increment += randoFiver;

      const dropStyle = `
          left: ${increment}%;
          bottom: ${randoFiver * 2 - 1 + 100}%;
          animation-delay: 0.${randoHundo}s;
          animation-duration: 0.5${randoHundo}s;
      `;
      const dropHTML = `
          <div class="drop" style="${dropStyle}">
              <div class="stem" style="animation-delay: 0.${randoHundo}s; animation-duration: 0.5${randoHundo}s;"></div>
              <div class="splat" style="animation-delay: 0.${randoHundo}s; animation-duration: 0.5${randoHundo}s;"></div>
          </div>
      `;

      drops += dropHTML;

      const backDropStyle = dropStyle.replace("left", "right");
      backDrops += dropHTML.replace(dropStyle, backDropStyle);
  }

  document.querySelector('.rain.front-row').innerHTML = drops;
  document.querySelector('.rain.back-row').innerHTML = backDrops;
};

// Toggle rain effect
document.querySelector('.splat-toggle.toggle')?.addEventListener('click', () => {
  document.querySelector('.rain-effect')?.classList.toggle('splat-toggle');
  document.querySelector('.splat-toggle.toggle')?.classList.toggle('active');
  makeItRain(100); // Adjust rain density here
});
