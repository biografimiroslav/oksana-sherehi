document.addEventListener('DOMContentLoaded', () => {
    // --- Команда ---
    fetch('http://127.0.0.1:5000/api/team')
        .then(response => {
            if (!response.ok) {
                throw new Error('Мережева помилка при отриманні даних');
            }
            return response.json();
        })
        .then(data => {
            const container = document.getElementById('team-list-container');
            container.innerHTML = ''; 

            data.team.forEach(member => {
                const li = document.createElement('li');
                li.className = 'teamItem';

                li.innerHTML = `
                    <img class="teamIMG" src="${member.image_url}" alt="Косметолог ${member.name} Ужгород" />
                    <h3 class="teamTitle">${member.name}</h3>
                    <p class="teamText">${member.role}</p>
                    <p class="teamDescription">${member.description}</p>
                `;

                container.appendChild(li);
            });
        })
        .catch(error => console.error('Не вдалося завантажити команду:', error));
    
    // --- Відгуки ---
    let currentPage = 1;
    const limitPerPage = 4; 
    
    const reviewsContainer = document.getElementById('reviews-container');
    const loadMoreBtn = document.getElementById('load-more-reviews');

    function loadReviews(page) {
        fetch(`http://127.0.0.1:5000/api/reviews?page=${page}&limit=${limitPerPage}`)
            .then(response => response.json())
            .then(data => {
                if (page === 1) reviewsContainer.innerHTML = '';

                data.reviews.forEach(review => {
                    const card = document.createElement('div');
                    card.className = 'review-card'; // CSS сам розфарбує все як треба!
                    
                    card.innerHTML = `
                        <p class="review-text">${review.text}</p>
                        <div class="review-author">
                          <h4 class="author-name">${review.name}</h4>
                          <p class="author-procedure">${review.procedure}</p>
                        </div>
                    `;
                    reviewsContainer.appendChild(card);
                });

                if (!data.has_more) {
                    loadMoreBtn.style.display = 'none';
                } else {
                    loadMoreBtn.style.display = 'inline-block';
                }
            })
            .catch(error => console.error('Помилка завантаження відгуків:', error));
    }

    loadReviews(currentPage);

    loadMoreBtn.addEventListener('click', () => {
        currentPage++; 
        loadReviews(currentPage); 
    });
});