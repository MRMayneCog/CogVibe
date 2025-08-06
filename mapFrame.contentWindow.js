                mapFrame.contentWindow.postMessage({ lat: userLat, lon: userLon }, '*');
            }

            const table = document.getElementById("parkrunTable");
            const rows = table.getElementsByTagName("tr");
            const distances = {};

            for (let i = 1; i < rows.length; i++) { // Start at 1 to skip header
                const row = rows[i];
                const parkrunLat = parseFloat(row.getAttribute('data-lat'));
                const parkrunLon = parseFloat(row.getAttribute('data-lon'));
                const distanceCell = row.getElementsByClassName('distance-cell')[0];

                if (!isNaN(parkrunLat) && !isNaN(parkrunLon)) {
                    const distance = haversineDistance(userLat, userLon, parkrunLat, parkrunLon);
                    const distanceText = distance.toFixed(1);
                    distanceCell.textContent = distanceText;
                    const key = `${parkrunLat},${parkrunLon}`;
                    distances[key] = distanceText;
                }
            }
            if (mapFrame) {
                mapFrame.contentWindow.postMessage({ type: 'distances', data: distances }, '*');
            }
            if (callback) {
                callback();
            } else {
        const tableBody = document.querySelector("#parkrunTable tbody");
        if (tableBody) {
            tableBody.addEventListener('click', (event) => {
                // Do not trigger row highlight if the directions button was clicked
                if (event.target.classList.contains('directions-button')) {
                    return;
                }
                const row = event.target.closest('tr');
                if (!row) return;

                const lat = parseFloat(row.getAttribute('data-lat'));
                const lon = parseFloat(row.getAttribute('data-lon'));

                const mapFrame = document.getElementById('mapFrame');
                if (mapFrame && mapFrame.contentWindow) {
                    mapFrame.contentWindow.postMessage({ type: 'highlight', lat: lat, lon: lon }, '*');
                    mapFrame.scrollIntoView({ behavior: 'smooth' });
                }
            });
        }

        window.addEventListener('message', (event) => {
            // A message from the map iframe has been received
            if (event.data && event.data.type === 'showInTable') {
                const parkrunId = event.data.id;
                const row = document.getElementById('row-' + parkrunId);

                if (row) {
                    // Remove highlight from any other row
                    document.querySelectorAll('.highlight-row').forEach(r => {
                        r.classList.remove('highlight-row');
                    });
                    // Add highlight to the new row
                    row.classList.add('highlight-row');
                    // Scroll to the row
                    row.scrollIntoView({ behavior: 'smooth', block: 'center' });
                }
            }
        });
    });
    </script>

</body>

