// ================= STAR RATING =================
const stars = document.querySelectorAll('#ratingStars i');
const ratingInput = document.getElementById('selectedRating');

stars.forEach(star => {
    star.addEventListener('click', () => {
        const rating = star.getAttribute('data-rate');
        ratingInput.value = rating;

        stars.forEach(s => {
            s.classList.remove('active');
            if (s.getAttribute('data-rate') <= rating) {
                s.classList.add('active');
            }
        });
    });
});

// ================= CHARACTER COUNTER =================
const textarea = document.getElementById('reviewText');
const charCount = document.getElementById('charCount');

textarea.addEventListener('input', () => {
    charCount.textContent = `${textarea.value.length} / 500`;
});
// ================= REVIEW FILTERS =================
const filterButtons = document.querySelectorAll('.review-filters button');
const reviewCards = document.querySelectorAll('.review-card[data-rating]');

filterButtons.forEach(button => {
    button.addEventListener('click', () => {

        // active button update
        filterButtons.forEach(btn => btn.classList.remove('active'));
        button.classList.add('active');

        const filter = button.getAttribute('data-filter');

        reviewCards.forEach(card => {
            const rating = card.getAttribute('data-rating');

            if (filter === 'all' || rating === filter) {
                card.style.display = 'block';
            } else {
                card.style.display = 'none';
            }
        });
    });
});

// ================= RATING BREAKDOWN =================
function updateBreakdown() {

    const counts = {1:0, 2:0, 3:0, 4:0, 5:0};
    const cards = document.querySelectorAll('.review-card[data-rating]');

    cards.forEach(card => {
        const rating = parseInt(card.dataset.rating);
        counts[rating]++;
    });

    const total = cards.length;

    for (let i = 1; i <= 5; i++) {
        const percent = total ? Math.round((counts[i] / total) * 100) : 0;

        document.getElementById(`bar${i}`).style.width = percent + '%';
        document.getElementById(`percent${i}`).textContent = percent + '%';
    }
}

updateBreakdown();