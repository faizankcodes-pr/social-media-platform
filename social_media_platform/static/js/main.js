function getCSRFToken() {
    return document.querySelector('meta[name="csrf-token"]').getAttribute('content');
}

function postRequest(url, body) {
    return fetch(url, {
        method: 'POST',
        headers: {
            'X-CSRFToken': getCSRFToken(),
            'X-Requested-With': 'XMLHttpRequest',
            ...(body instanceof URLSearchParams ? { 'Content-Type': 'application/x-www-form-urlencoded' } : {})
        },
        body: body || new URLSearchParams()
    }).then(res => res.json());
}

document.addEventListener('DOMContentLoaded', function () {

    // LIKE / UNLIKE
    document.querySelectorAll('.like-btn').forEach(btn => {
        btn.addEventListener('click', function () {
            const postId = this.dataset.postId;
            postRequest(`/post/${postId}/like/`).then(data => {
                if (data.error) return;
                const icon = this.querySelector('.like-icon');
                const count = this.querySelector('.like-count');
                count.textContent = data.total_likes;
                if (data.liked) {
                    icon.textContent = '❤️';
                    this.classList.add('liked');
                } else {
                    icon.textContent = '🤍';
                    this.classList.remove('liked');
                }
            }).catch(err => console.error('Like error:', err));
        });
    });

    // TOGGLE COMMENTS SECTION
    document.querySelectorAll('.comment-toggle-btn').forEach(btn => {
        btn.addEventListener('click', function () {
            const postId = this.dataset.postId;
            if (!postId) return;
            const section = document.getElementById(`comments-${postId}`);
            if (section) {
                section.style.display = section.style.display === 'none' ? 'block' : 'none';
            }
        });
    });

    // ADD COMMENT (AJAX)
    document.querySelectorAll('.comment-form').forEach(form => {
        form.addEventListener('submit', function (e) {
            e.preventDefault();
            const postId = this.dataset.postId;
            const input = this.querySelector('input[name="content"]');
            const content = input.value.trim();
            if (!content) return;

            const body = new URLSearchParams();
            body.append('content', content);

            postRequest(`/post/${postId}/comment/`, body).then(data => {
                if (data.error) {
                    alert(data.error);
                    return;
                }
                const list = this.parentElement.querySelector('.comments-list');
                const div = document.createElement('div');
                div.className = 'comment';
                div.innerHTML = `<strong>${data.author}</strong> ${data.content}`;
                list.appendChild(div);
                input.value = '';

                // Update comment count(s) for this post across the page
                document.querySelectorAll(`[data-post-id="${postId}"] .comment-count`).forEach(el => {
                    el.textContent = data.total_comments;
                });
            }).catch(err => console.error('Comment error:', err));
        });
    });

    // FOLLOW / UNFOLLOW (profile page big button)
    document.querySelectorAll('.follow-btn').forEach(btn => {
        btn.addEventListener('click', function () {
            const username = this.dataset.username;
            postRequest(`/follow/${username}/`).then(data => {
                if (data.error) {
                    alert(data.error);
                    return;
                }
                this.textContent = data.following ? 'Unfollow' : 'Follow';
                this.classList.toggle('following', data.following);
                const followerCountEl = document.querySelector('.follower-count');
                if (followerCountEl) followerCountEl.textContent = data.follower_count;
            }).catch(err => console.error('Follow error:', err));
        });
    });

    // FOLLOW / UNFOLLOW (sidebar mini button)
    document.querySelectorAll('.follow-btn-mini').forEach(btn => {
        btn.addEventListener('click', function () {
            const username = this.dataset.username;
            postRequest(`/follow/${username}/`).then(data => {
                if (data.error) {
                    alert(data.error);
                    return;
                }
                this.textContent = data.following ? 'Following' : 'Follow';
                this.classList.toggle('following', data.following);
            }).catch(err => console.error('Follow error:', err));
        });
    });

});
