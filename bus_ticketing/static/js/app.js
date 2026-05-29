document.addEventListener('DOMContentLoaded', function() {
    console.log("App loaded successfully!");

    // 1. Backend se cities fetch karna aur dono dropdowns mein bharna
    fetch('/api/cities')
        .then(response => response.json())
        .then(data => {
            const fromSelect = document.getElementById('from-city');
            const toSelect = document.getElementById('to-city');

            if (fromSelect && toSelect) {
                // Pehle default options ko clear nahi karna hai toh hata dein, 
                // ya phir sirf 'Sheher chunein' wala option rehne dein
                data.forEach(city => {
                    let optionFrom = document.createElement('option');
                    optionFrom.value = city;
                    optionFrom.textContent = city;
                    fromSelect.appendChild(optionFrom);

                    let optionTo = document.createElement('option');
                    optionTo.value = city;
                    optionTo.textContent = city;
                    toSelect.appendChild(optionTo);
                });
            }
        })
        .catch(error => console.error('Error fetching cities:', error));

    // 2. Form submission ko handle karna
    const searchForm = document.querySelector('form');
    if (searchForm) {
        searchForm.addEventListener('submit', function(e) {
            console.log("Form is submitting to server...");
            // Agar aap chahti hain ki page refresh na ho, toh yahan e.preventDefault() add kar dein
            // Lekin kyunki aapne form mein action="/search" diya hai, 
            // toh page refresh hokar result page dikha dega, jo ki sahi hai!
        });
    }
});