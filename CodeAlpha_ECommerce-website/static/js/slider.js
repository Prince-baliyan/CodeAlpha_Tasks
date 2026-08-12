const heroCarousel = document.getElementById('heroCarousel');
if (heroCarousel) {
  new bootstrap.Carousel(heroCarousel, {
    interval: 5500,
    ride: 'carousel',
    pause: false,
    wrap: true,
  });
}
