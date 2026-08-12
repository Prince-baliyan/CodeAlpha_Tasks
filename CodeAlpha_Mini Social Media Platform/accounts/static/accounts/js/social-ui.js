(function () {
    'use strict';

    /*
     * =========================================================
     * MINI SOCIAL - social-ui.js
     * =========================================================
     *
     * AJAX:
     * 1. Like / Unlike
     * 2. Follow / Unfollow
     * 3. Add Comment
     * 4. Delete Comment
     *
     * Normal:
     * 5. Delete Post
     * 6. Three-dot menu
     * 7. More menu
     * 8. Profile link copy
     * 9. Profile editor
     * 10. Image preview
     *
     * IMPORTANT:
     * AJAX requests do NOT reload the page.
     * Therefore scroll position remains unchanged.
     * =========================================================
     */


    /* =========================================================
       BASIC HELPERS
    ========================================================= */

    function getCSRFToken() {
        const input = document.querySelector(
            'input[name="csrfmiddlewaretoken"]'
        );

        if (input && input.value) {
            return input.value;
        }

        const cookie = document.cookie
            .split('; ')
            .find(function (row) {
                return row.startsWith('csrftoken=');
            });

        if (cookie) {
            return decodeURIComponent(
                cookie.split('=')[1]
            );
        }

        return '';
    }


    function getPostElement(postId) {
        if (!postId) {
            return null;
        }

        return document.querySelector(
            '.feed-post[data-post-id="' +
            CSS.escape(String(postId)) +
            '"]'
        );
    }


    function showToast(message) {
        const toast = document.querySelector(
            '[data-copy-toast]'
        );

        if (!toast) {
            return;
        }

        toast.textContent = message;
        toast.classList.add('is-visible');

        clearTimeout(showToast.timer);

        showToast.timer = setTimeout(function () {
            toast.classList.remove('is-visible');
        }, 2400);
    }


    function getCSRFHeaders() {
        const token = getCSRFToken();

        const headers = {
            'X-Requested-With': 'XMLHttpRequest'
        };

        if (token) {
            headers['X-CSRFToken'] = token;
        }

        return headers;
    }


    async function sendAjaxRequest(url, formData) {
        const response = await fetch(
            url,
            {
                method: 'POST',
                body: formData,
                credentials: 'same-origin',
                headers: getCSRFHeaders(),
                redirect: 'follow'
            }
        );

        let data = null;

        try {
            data = await response.json();
        } catch (error) {
            throw new Error(
                'Server returned an invalid response.'
            );
        }

        if (!response.ok || !data.success) {
            throw new Error(
                data && data.message
                    ? data.message
                    : 'Request failed.'
            );
        }

        return data;
    }


    /* =========================================================
       MORE MENU
    ========================================================= */

    const moreMenus = Array.from(
        document.querySelectorAll('.more-menu')
    );


    function setMoreMenuOpen(
        container,
        isOpen
    ) {
        if (!container) {
            return;
        }

        const button = container.querySelector(
            '.more-button'
        );

        const dropdown = container.querySelector(
            '.more-dropdown'
        );

        if (!button || !dropdown) {
            return;
        }

        dropdown.classList.toggle(
            'is-open',
            isOpen
        );

        button.setAttribute(
            'aria-expanded',
            String(isOpen)
        );
    }


    function closeMoreMenus() {
        moreMenus.forEach(function (container) {
            setMoreMenuOpen(
                container,
                false
            );
        });
    }


    moreMenus.forEach(function (container) {
        const button = container.querySelector(
            '.more-button'
        );

        const dropdown = container.querySelector(
            '.more-dropdown'
        );

        if (!button || !dropdown) {
            return;
        }

        setMoreMenuOpen(
            container,
            false
        );

        button.addEventListener(
            'click',
            function (event) {
                event.preventDefault();
                event.stopPropagation();

                const isOpen =
                    dropdown.classList.contains(
                        'is-open'
                    );

                closeMoreMenus();
                closePostMenus();

                if (!isOpen) {
                    setMoreMenuOpen(
                        container,
                        true
                    );
                }
            }
        );
    });


    /* =========================================================
       POST THREE-DOT MENU
    ========================================================= */

    function getPostMenus() {
        return Array.from(
            document.querySelectorAll(
                '[data-menu-container]'
            )
        );
    }


    function setPostMenuOpen(
        container,
        isOpen
    ) {
        if (!container) {
            return;
        }

        const button = container.querySelector(
            '[data-menu-toggle]'
        );

        const menu = container.querySelector(
            '[data-menu]'
        );

        if (!button || !menu) {
            return;
        }

        menu.classList.toggle(
            'is-open',
            isOpen
        );

        menu.setAttribute(
            'aria-hidden',
            String(!isOpen)
        );

        button.setAttribute(
            'aria-expanded',
            String(isOpen)
        );
    }


    function closePostMenus() {
        getPostMenus().forEach(
            function (container) {
                setPostMenuOpen(
                    container,
                    false
                );
            }
        );
    }


    function initializePostMenus() {
        getPostMenus().forEach(
            function (container) {
                const button = container.querySelector(
                    '[data-menu-toggle]'
                );

                const menu = container.querySelector(
                    '[data-menu]'
                );

                if (!button || !menu) {
                    return;
                }

                if (
                    button.dataset.menuInitialized ===
                    'true'
                ) {
                    return;
                }

                button.dataset.menuInitialized =
                    'true';

                setPostMenuOpen(
                    container,
                    false
                );

                button.addEventListener(
                    'click',
                    function (event) {
                        event.preventDefault();
                        event.stopPropagation();

                        const isOpen =
                            menu.classList.contains(
                                'is-open'
                            );

                        closePostMenus();
                        closeMoreMenus();

                        if (!isOpen) {
                            setPostMenuOpen(
                                container,
                                true
                            );
                        }
                    }
                );
            }
        );
    }


    initializePostMenus();


    /* =========================================================
       OUTSIDE CLICK
    ========================================================= */

    document.addEventListener(
        'click',
        function (event) {

            if (
                !event.target.closest(
                    '[data-menu-container]'
                )
            ) {
                closePostMenus();
            }

            if (
                !event.target.closest(
                    '.more-menu'
                )
            ) {
                closeMoreMenus();
            }
        }
    );


    /* =========================================================
       ESCAPE KEY
    ========================================================= */

    document.addEventListener(
        'keydown',
        function (event) {

            if (event.key !== 'Escape') {
                return;
            }

            closePostMenus();
            closeMoreMenus();

            if (
                commentModal &&
                commentModal.classList.contains(
                    'is-open'
                )
            ) {
                closeCommentModal();
            }
        }
    );


    /* =========================================================
       COPY PROFILE LINK
    ========================================================= */

    document
        .querySelectorAll(
            '[data-copy-profile-link]'
        )
        .forEach(function (button) {

            button.addEventListener(
                'click',
                async function (event) {

                    event.preventDefault();

                    try {
                        if (
                            navigator.clipboard &&
                            navigator.clipboard.writeText
                        ) {
                            await navigator.clipboard.writeText(
                                window.location.href
                            );
                        } else {
                            throw new Error(
                                'Clipboard unavailable'
                            );
                        }

                    } catch (error) {

                        const input =
                            document.createElement(
                                'input'
                            );

                        input.value =
                            window.location.href;

                        input.style.position =
                            'fixed';

                        input.style.opacity =
                            '0';

                        document.body.appendChild(
                            input
                        );

                        input.select();

                        try {
                            document.execCommand(
                                'copy'
                            );
                        } catch (copyError) {
                            // Ignore clipboard fallback error.
                        }

                        input.remove();
                    }

                    showToast(
                        'Profile link copied'
                    );

                    closePostMenus();
                    closeMoreMenus();
                }
            );
        });


    /* =========================================================
       PROFILE EDITOR
    ========================================================= */

    const editPanel =
        document.getElementById(
            'edit-profile-panel'
        );


    function openProfileEditor(
        focusTarget
    ) {
        if (!editPanel) {
            return;
        }

        editPanel.hidden = false;

        closePostMenus();
        closeMoreMenus();

        editPanel.scrollIntoView({
            behavior: 'smooth',
            block: 'nearest'
        });

        if (focusTarget) {
            const target =
                document.getElementById(
                    focusTarget
                );

            if (target) {
                setTimeout(function () {
                    target.focus({
                        preventScroll: true
                    });
                }, 150);
            }
        }
    }


    document
        .querySelectorAll(
            '[data-open-profile-editor]'
        )
        .forEach(function (button) {

            button.addEventListener(
                'click',
                function (event) {

                    event.preventDefault();

                    openProfileEditor(
                        button.dataset
                            .openProfileEditor
                    );
                }
            );
        });


    document
        .querySelectorAll(
            '[data-cancel-profile-edit]'
        )
        .forEach(function (button) {

            button.addEventListener(
                'click',
                function (event) {

                    event.preventDefault();

                    if (editPanel) {
                        editPanel.hidden = true;
                    }
                }
            );
        });


    /* =========================================================
       COMMENT MODAL
    ========================================================= */

    const commentModal =
        document.getElementById(
            'comment-modal'
        );

    let activePostId = null;


    function getCommentDataElement(
        postId
    ) {
        const post =
            getPostElement(postId);

        if (!post) {
            return null;
        }

        return post.querySelector(
            '.post-comments-data'
        );
    }


    function getCommentsHTML(
        postId
    ) {
        const commentsData =
            getCommentDataElement(
                postId
            );

        if (!commentsData) {
            return '';
        }

        return commentsData.innerHTML.trim();
    }


    function updateModalComments(
        postId
    ) {
        if (!commentModal) {
            return;
        }

        const list =
            document.getElementById(
                'modal-comments-list'
            );

        if (!list) {
            return;
        }

        const html =
            getCommentsHTML(
                postId
            );

        if (html) {
            list.innerHTML = html;
        } else {
            list.innerHTML =
                '<p class="no-comments">' +
                'No comments yet.' +
                '</p>';
        }
    }


    function openCommentModal(
        postId,
        commentUrl
    ) {
        if (!commentModal) {
            return;
        }

        activePostId =
            String(postId);

        updateModalComments(
            activePostId
        );

        const form =
            document.getElementById(
                'modal-comment-form'
            );

        if (form && commentUrl) {
            form.action =
                commentUrl;
        }

        commentModal.classList.add(
            'is-open'
        );

        commentModal.setAttribute(
            'aria-hidden',
            'false'
        );

        document.body.style.overflow =
            'hidden';

        if (form) {
            const input =
                form.querySelector(
                    'input[name="content"]'
                );

            if (input) {
                setTimeout(function () {
                    input.focus();
                }, 100);
            }
        }
    }


    function closeCommentModal() {
        if (!commentModal) {
            return;
        }

        commentModal.classList.remove(
            'is-open'
        );

        commentModal.setAttribute(
            'aria-hidden',
            'true'
        );

        document.body.style.overflow =
            '';

        activePostId = null;
    }


    if (commentModal) {

        const closeButton =
            commentModal.querySelector(
                '.modal-close'
            );

        const backdrop =
            commentModal.querySelector(
                '.modal-backdrop'
            );

        if (closeButton) {
            closeButton.addEventListener(
                'click',
                function (event) {

                    event.preventDefault();

                    closeCommentModal();
                }
            );
        }

        if (backdrop) {
            backdrop.addEventListener(
                'click',
                function (event) {

                    event.preventDefault();

                    closeCommentModal();
                }
            );
        }
    }


    /* =========================================================
       COMMENT BUTTON
    ========================================================= */

    document.addEventListener(
        'click',
        function (event) {

            const button =
                event.target.closest(
                    '.comment-btn'
                );

            if (!button) {
                return;
            }

            event.preventDefault();

            const postId =
                button.dataset.postId;

            const commentUrl =
                button.dataset.commentUrl;

            if (
                !postId ||
                !commentUrl
            ) {
                console.error(
                    'Comment button is missing postId or commentUrl.'
                );

                return;
            }

            openCommentModal(
                postId,
                commentUrl
            );
        }
    );


    /* =========================================================
       UPDATE COMMENT DATA IN POST
    ========================================================= */

    function escapeHTML(value) {
        const div =
            document.createElement(
                'div'
            );

        div.textContent =
            value == null
                ? ''
                : String(value);

        return div.innerHTML;
    }


    function buildCommentsHTML(
        comments
    ) {
        if (
            !Array.isArray(comments) ||
            comments.length === 0
        ) {
            return (
                '<p class="no-comments">' +
                'No comments yet.' +
                '</p>'
            );
        }

        return comments.map(
            function (comment) {

                let deleteButton = '';

                if (comment.is_owner) {
                    deleteButton =
                        '<form method="post" ' +
                        'action="' +
                        escapeHTML(
                            comment.delete_url
                        ) +
                        '" ' +
                        'class="comment-delete-form">' +

                        '<input type="hidden" ' +
                        'name="csrfmiddlewaretoken" ' +
                        'value="' +
                        escapeHTML(
                            getCSRFToken()
                        ) +
                        '">' +

                        '<button type="submit" ' +
                        'class="comment-delete-button" ' +
                        'aria-label="Delete comment">' +
                        'Delete' +
                        '</button>' +

                        '</form>';
                }

                return (
                    '<div class="comment-item">' +

                    '<div class="comment-content">' +

                    '<strong>' +
                    escapeHTML(
                        comment.username
                    ) +
                    '</strong>' +

                    '<span>' +
                    escapeHTML(
                        comment.content
                    ) +
                    '</span>' +

                    '</div>' +

                    deleteButton +

                    '</div>'
                );
            }
        ).join('');
    }


    function updatePostComments(
        postId,
        comments
    ) {
        const post =
            getPostElement(postId);

        if (!post) {
            return;
        }

        const commentsData =
            post.querySelector(
                '.post-comments-data'
            );

        if (commentsData) {
            commentsData.innerHTML =
                buildCommentsHTML(
                    comments
                );
        }
    }


    function updateCommentCount(
        postId,
        count
    ) {
        const post =
            getPostElement(postId);

        if (!post) {
            return;
        }

        const counts =
            post.querySelector(
                '.post-counts'
            );

        if (!counts) {
            return;
        }

        const text =
            counts.textContent;

        const likeMatch =
            text.match(
                /(\d+)\s*likes?/i
            );

        const likeCount =
            likeMatch
                ? likeMatch[1]
                : '0';

        counts.textContent =
            likeCount +
            ' likes · ' +
            count +
            ' comments';
    }


    /* =========================================================
       AJAX COMMENT ADD
    ========================================================= */

    document.addEventListener(
        'submit',
        async function (event) {

            const form =
                event.target.closest(
                    '#modal-comment-form'
                );

            if (!form) {
                return;
            }

            event.preventDefault();

            if (!activePostId) {
                showToast(
                    'No post selected.'
                );

                return;
            }

            const input =
                form.querySelector(
                    'input[name="content"]'
                );

            const submitButton =
                form.querySelector(
                    'button[type="submit"]'
                );

            if (
                !input ||
                !input.value.trim()
            ) {
                return;
            }

            const originalText =
                submitButton
                    ? submitButton.textContent
                    : 'Post';

            if (submitButton) {
                submitButton.disabled =
                    true;

                submitButton.textContent =
                    'Posting...';
            }

            try {

                const formData =
                    new FormData(form);

                const data =
                    await sendAjaxRequest(
                        form.action,
                        formData
                    );

                /*
                 * IMPORTANT:
                 * Do NOT close the modal.
                 */
                updatePostComments(
                    activePostId,
                    data.comments
                );

                updateCommentCount(
                    activePostId,
                    data.comment_count
                );

                updateModalComments(
                    activePostId
                );

                input.value = '';

                input.focus();

                showToast(
                    'Comment added'
                );

            } catch (error) {

                console.error(
                    'Comment submission error:',
                    error
                );

                showToast(
                    error.message ||
                    'Unable to add comment.'
                );

            } finally {

                if (submitButton) {
                    submitButton.disabled =
                        false;

                    submitButton.textContent =
                        originalText;
                }
            }
        }
    );


    /* =========================================================
       AJAX LIKE
    ========================================================= */

    document.addEventListener(
        'submit',
        async function (event) {

            const form =
                event.target.closest(
                    'form.like-form'
                );

            if (!form) {
                return;
            }

            event.preventDefault();

            const post =
                form.closest(
                    '.feed-post'
                );

            if (!post) {
                return;
            }

            const postId =
                post.dataset.postId;

            const button =
                form.querySelector(
                    'button[type="submit"]'
                );

            if (button) {
                button.disabled =
                    true;
            }

            try {

                const formData =
                    new FormData(form);

                const data =
                    await sendAjaxRequest(
                        form.action,
                        formData
                    );

                const counts =
                    post.querySelector(
                        '.post-counts'
                    );

                if (counts) {

                    const commentMatch =
                        counts.textContent.match(
                            /(\d+)\s*comments?/i
                        );

                    const commentCount =
                        commentMatch
                            ? commentMatch[1]
                            : '0';

                    counts.textContent =
                        data.like_count +
                        ' likes · ' +
                        commentCount +
                        ' comments';
                }

                if (button) {

                    const heart =
                        button.querySelector(
                            'span'
                        );

                    if (heart) {
                        heart.innerHTML =
                            data.liked
                                ? '&#9829;'
                                : '&#9825;';
                    }

                    button.classList.toggle(
                        'liked',
                        data.liked
                    );
                }

            } catch (error) {

                console.error(
                    'Like error:',
                    error
                );

                showToast(
                    error.message ||
                    'Unable to update like.'
                );

            } finally {

                if (button) {
                    button.disabled =
                        false;
                }
            }
        }
    );


    /* =========================================================
       AJAX FOLLOW
    ========================================================= */

    document.addEventListener(
        'submit',
        async function (event) {

            const form =
                event.target.closest(
                    'form.follow-form'
                );

            if (!form) {
                return;
            }

            event.preventDefault();

            const button =
                form.querySelector(
                    'button'
                );

            if (!button) {
                return;
            }

            button.disabled =
                true;

            try {

                const formData =
                    new FormData(form);

                const data =
                    await sendAjaxRequest(
                        form.action,
                        formData
                    );

                if (data.following) {

                    button.textContent =
                        'Following';

                    button.classList.add(
                        'following'
                    );

                } else {

                    button.textContent =
                        'Follow';

                    button.classList.remove(
                        'following'
                    );
                }

                showToast(
                    data.following
                        ? 'Following ' +
                          data.username
                        : 'Unfollowed ' +
                          data.username
                );

            } catch (error) {

                console.error(
                    'Follow error:',
                    error
                );

                showToast(
                    error.message ||
                    'Unable to update follow.'
                );

            } finally {

                button.disabled =
                    false;
            }
        }
    );


    /* =========================================================
       AJAX COMMENT DELETE
    ========================================================= */

    document.addEventListener(
        'submit',
        async function (event) {

            const form =
                event.target.closest(
                    'form.comment-delete-form'
                );

            if (!form) {
                return;
            }

            event.preventDefault();

            if (!activePostId) {
                return;
            }

            const confirmed =
                window.confirm(
                    'Are you sure you want to delete this comment?'
                );

            if (!confirmed) {
                return;
            }

            const button =
                form.querySelector(
                    'button[type="submit"]'
                );

            if (button) {
                button.disabled =
                    true;
            }

            try {

                const formData =
                    new FormData(form);

                const data =
                    await sendAjaxRequest(
                        form.action,
                        formData
                    );

                /*
                 * Keep popup open.
                 */
                updatePostComments(
                    activePostId,
                    data.comments
                );

                updateCommentCount(
                    activePostId,
                    data.comment_count
                );

                updateModalComments(
                    activePostId
                );

                showToast(
                    'Comment deleted'
                );

            } catch (error) {

                console.error(
                    'Comment delete error:',
                    error
                );

                showToast(
                    error.message ||
                    'Unable to delete comment.'
                );

            } finally {

                if (button) {
                    button.disabled =
                        false;
                }
            }
        }
    );


    /* =========================================================
       POST DELETE
    ========================================================= */

    document.addEventListener(
        'submit',
        function (event) {

            const form =
                event.target.closest(
                    'form[action*="/delete/"]'
                );

            if (!form) {
                return;
            }

            /*
             * Post deletion remains normal Django POST.
             */
        }
    );


    /* =========================================================
       PROFILE EDIT QUERY PARAMETERS
    ========================================================= */

    const searchParams =
        new URLSearchParams(
            window.location.search
        );


    if (
        searchParams.get('edit') ===
        'picture'
    ) {
        openProfileEditor(
            'id_profile_picture'
        );
    }


    if (
        searchParams.get('edit') ===
        'true'
    ) {
        openProfileEditor(
            'edit-profile-btn'
        );
    }


    /* =========================================================
       IMAGE UPLOAD / PREVIEW
    ========================================================= */

    document
        .querySelectorAll(
            '[data-image-input]'
        )
        .forEach(function (input) {

            const preview =
                document.getElementById(
                    input.dataset.previewTarget
                );

            const image =
                document.getElementById(
                    input.dataset.previewImage
                );

            const clearButton =
                preview
                    ? preview.querySelector(
                        '[data-preview-clear]'
                    )
                    : null;


            input.addEventListener(
                'change',
                function () {

                    const file =
                        input.files &&
                        input.files[0];

                    if (!file) {

                        if (preview) {
                            preview.hidden =
                                true;
                        }

                        if (image) {
                            image.removeAttribute(
                                'src'
                            );
                        }

                        return;
                    }


                    if (
                        !preview ||
                        !image
                    ) {
                        return;
                    }


                    if (
                        !file.type.startsWith(
                            'image/'
                        )
                    ) {

                        input.value =
                            '';

                        preview.hidden =
                            true;

                        image.removeAttribute(
                            'src'
                        );

                        showToast(
                            'Please select an image file.'
                        );

                        return;
                    }


                    const reader =
                        new FileReader();


                    reader.onload =
                        function (event) {

                            image.src =
                                event.target.result;

                            preview.hidden =
                                false;
                        };


                    reader.onerror =
                        function () {

                            input.value =
                                '';

                            preview.hidden =
                                true;

                            image.removeAttribute(
                                'src'
                            );

                            showToast(
                                'Unable to preview this image.'
                            );
                        };


                    reader.readAsDataURL(
                        file
                    );
                }
            );


            if (clearButton) {

                clearButton.addEventListener(
                    'click',
                    function (event) {

                        event.preventDefault();

                        input.value =
                            '';

                        if (image) {
                            image.removeAttribute(
                                'src'
                            );
                        }

                        if (preview) {
                            preview.hidden =
                                true;
                        }
                    }
                );
            }
        });


        /* =========================================================
   FOLLOWERS / FOLLOWING MODALS
========================================================= */

const followersModal =
    document.getElementById('followers-modal');

const followingModal =
    document.getElementById('following-modal');


function openSocialModal(modal) {

    if (!modal) {
        return;
    }

    modal.classList.add('is-open');

    modal.setAttribute(
        'aria-hidden',
        'false'
    );

    document.body.classList.add(
        'social-modal-open'
    );
}


function closeSocialModal(modal) {

    if (!modal) {
        return;
    }

    modal.classList.remove('is-open');

    modal.setAttribute(
        'aria-hidden',
        'true'
    );

    if (
        !document.querySelector(
            '.social-list-modal.is-open'
        )
    ) {
        document.body.classList.remove(
            'social-modal-open'
        );
    }
}


/* Followers Open */

document
    .querySelectorAll(
        '[data-followers-modal-open]'
    )
    .forEach(function (button) {

        button.addEventListener(
            'click',
            function (event) {

                event.preventDefault();

                openSocialModal(
                    followersModal
                );

            }
        );

    });


/* Followers Close */

document
    .querySelectorAll(
        '[data-followers-modal-close]'
    )
    .forEach(function (button) {

        button.addEventListener(
            'click',
            function (event) {

                event.preventDefault();

                closeSocialModal(
                    followersModal
                );

            }
        );

    });


    /* Following Open */

    document
        .querySelectorAll(
            '[data-following-modal-open]'
        )
        .forEach(function (button) {

            button.addEventListener(
                'click',
                function (event) {

                    event.preventDefault();

                    openSocialModal(
                        followingModal
                    );

                }
            );

        });


    /* Following Close */

    document
        .querySelectorAll(
            '[data-following-modal-close]'
        )
        .forEach(function (button) {

            button.addEventListener(
                'click',
                function (event) {

                    event.preventDefault();

                    closeSocialModal(
                        followingModal
                    );

                }
            );

        });


    /* Escape */

    document.addEventListener(
        'keydown',
        function (event) {

            if (event.key !== 'Escape') {
                return;
            }

            closeSocialModal(
                followersModal
            );

            closeSocialModal(
                followingModal
            );

        }
    );


})();


   