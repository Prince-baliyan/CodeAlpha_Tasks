document.addEventListener('DOMContentLoaded', () => {
  const revealItems = document.querySelectorAll('.reveal');
  const observer = new IntersectionObserver((entries) => {
    entries.forEach((entry) => {
      if (entry.isIntersecting) {
        entry.target.classList.add('is-visible');
      }
    });
  }, { threshold: 0.15 });

  revealItems.forEach((item) => observer.observe(item));

  const backToTop = document.querySelector('.back-to-top');
  if (backToTop) {
    const toggleBackToTop = () => {
      backToTop.style.display = window.scrollY > 600 ? 'flex' : 'none';
    };
    toggleBackToTop();
    window.addEventListener('scroll', toggleBackToTop);
    backToTop.addEventListener('click', () => window.scrollTo({ top: 0, behavior: 'smooth' }));
  }

  const toastEl = document.querySelector('.toast');
  if (toastEl) {
    setTimeout(() => {
      toastEl.classList.remove('show');
    }, 4000);
  }

  document.querySelectorAll('.product-thumb').forEach((thumb) => {
    thumb.addEventListener('click', (event) => {
      event.preventDefault();
      const img = thumb.getAttribute('data-image');
      const main = document.getElementById('main-product-image');
      if (main && img) {
        main.classList.add('is-transitioning');
        setTimeout(() => {
          main.setAttribute('src', img);
          main.classList.remove('is-transitioning');
        }, 140);
      }
      document.querySelectorAll('.product-thumb').forEach((item) => item.classList.remove('active'));
      thumb.classList.add('active');
    });
  });

  const productGallery = document.querySelector('.product-gallery');
  if (productGallery) {
    productGallery.classList.add('gallery-ready');
  }

  document.querySelectorAll('.share-trigger').forEach((button) => {
    button.addEventListener('click', async () => {
      const shareUrl = button.getAttribute('data-share-url') || window.location.href;
      const shareTitle = button.getAttribute('data-share-title') || 'Cartify product';
      if (navigator.share) {
        try {
          await navigator.share({ title: shareTitle, url: shareUrl });
          return;
        } catch (error) {
          // Fall back to copy link
        }
      }
      navigator.clipboard.writeText(shareUrl).then(() => {
        button.textContent = 'Link copied';
        setTimeout(() => {
          button.textContent = 'Share';
        }, 1800);
      });
    });
  });

  document.querySelectorAll('a[data-no-scroll="true"]').forEach((link) => {
    link.addEventListener('click', (event) => {
      const target = link.getAttribute('href');
      if (!target || target.startsWith('#')) {
        event.preventDefault();
        return;
      }
      if (window.location.pathname === target) {
        event.preventDefault();
      }
    });
  });
});
