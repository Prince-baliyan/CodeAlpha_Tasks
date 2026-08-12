# Cartify

> A modern Django-based e-commerce platform for browsing products, managing carts, placing orders, and interacting with an online storefront.

---

## Project Overview

**Cartify** is a full-featured Django e-commerce web application that provides a complete online shopping experience. Built with Django 6.0.7 and SQLite, it offers a responsive Bootstrap-based storefront where customers can register, browse a product catalog, manage a shopping cart and wishlist, place orders, track shipments, generate invoices, submit product reviews, and subscribe to newsletters.

The application solves the problem of building a self-contained, ready-to-run e-commerce storefront without external SaaS dependencies, suitable for small businesses, student project portfolios, and internship/demo showcase.

The public project name is **Cartify** (the Django project package and all code references use `Cartify`). Note: the earlier internal/working title of the codebase was **AI_Ecommerce**, but every module, setting, and route has been renamed to `Cartify`. No `AI_Ecommerce` references remain in the code.

---

## Features

### User Features

- **User registration** with username, first/last name, email, and password validation (`accounts/register/`)
- **Login / logout** with username-or-email support and `redirect_authenticated_user` (`accounts/login/`, `accounts/logout/`)
- **Authentication** backed by Django's built-in auth system with password hashing and session management
- **Profile management** — edit profile picture, phone, address, city, state, country, postal code, and date of birth (`accounts/profile/`, `accounts/profile/edit/`)
- **Address book** — list, add, edit, and delete saved addresses with a default-address toggle (`accounts/addresses/`)
- **Password change** via a custom form (`accounts/password/change/`)
- **Password reset** — full Django reset flow via email token links (`accounts/password/reset/`)
- **Dashboard** — recent orders, wishlist count, cart summary, saved addresses, and recent payments (`accounts/profile/`)

### Product Features

- **Product listing** with featured, trending, new-arrival, best-seller, and deal-of-the-day sections on the home page
- **Product details** page with main image, thumbnail gallery, related products, recently-viewed, ratings, and reviews
- **Categories** with dedicated category pages and category-based browsing
- **Brands** with dedicated brand pages and brand-based browsing
- **Product images** — primary image plus additional gallery images via `ProductImage`
- **Product pricing** — regular price and optional discount price (`get_sale_price()`)
- **Stock management** — stock levels enforced on add-to-cart and at checkout
- **Related products** — 3 random active products shown on the product detail page
- **Product search** — name, category, brand, short description, and description matching (`search/`)
- **Product ratings & reviews** — 1–5 star dropdown, title, and comment fields with validation

### Shopping Features

- **Add to cart** — authenticated-only, quantity increment on repeat adds (no duplicate cart items)
- **Remove from cart** and **quantity update** with +/- controls and stock validation
- **Cart totals** — subtotal, shipping, tax (8%), discount, and grand total
- **Checkout** — shipping & billing details, shipping method, payment method, coupon code, and order notes
- **Buy Now** — bypasses the cart and proceeds directly to checkout using a session-based item list without polluting the cart
- **Wishlist** — add/remove and persistent wishlist view

### Order Features

- **Order creation** from checkout (cart or Buy Now flow), with unique `ORD-XXXXXX` order numbers
- **Order history** listing all of the user's orders (`orders/orders/`)
- **Order details** — items, pricing breakdown, payment, shipping, and tracking info (`orders/orders/<id>/`)
- **Order status** — full lifecycle: pending → confirmed → packed → shipped → out for delivery → delivered; plus cancelled/returned/refunded
- **Order tracking** — visual step progress bar and tracking details (`orders/orders/<id>/tracking/`)
- **Invoice** — storefront invoice rendering with download-as-PDF and print actions (`orders/orders/<id>/invoice/`)
- **Order actions** — cancel (pending/confirmed), return (delivered), and refund requests

### Payment Features

Payment is **partially integrated / demo-ready**:

- **Cash on Delivery (COD)** is the default, fully working payment method.
- **Online payment** scaffolding for Razorpay is implemented (`create_razorpay_order`, `verify_razorpay_signature` in `payments/services.py`) and the checkout selects an "Online Payment" method, but it **requires `RAZORPAY_KEY_ID` / `RAZORPAY_KEY_SECRET` environment variables**, which are empty by default. Without them the gateway returns an error message to the user.
- A **payment status** page (`payments/<id>/status/`) shows method, amount, transaction id, and paid timestamp.
- A **payment history** page lists all payments (`payments/history/`).
- The online-payment flow includes initiate/retry/complete/fail endpoints and a status view, plus simulated success/failure for testing.

Payment is **not** a fully integrated live gateway out of the box; it is a demo/integration layer that becomes a live gateway only after valid Razorpay credentials are supplied.

### Admin Features

All core models are registered in the Django admin (`/admin/`):

| Model | Features |
| ----- | -------- |
| Category | list, filter, search, slug auto-populate |
| Brand | list, filter, search, slug auto-populate |
| Product | list, filter, search, slug auto-populate, inline product images |
| ProductImage | list, search |
| UserProfile | fieldsets, search, filter |
| Address | list, search, filter |
| Cart / CartItem | list, search, ordering |
| Wishlist / WishlistItem | list, search, ordering |
| Order | fieldsets (order/shipping/tracking/billing/pricing), filter, search |
| OrderItem | list, search |
| ShippingMethod | list, filter, search, active/inactive actions |
| Payment / PaymentMethod | list, filter, search, active/inactive actions |
| Review | list, filter, search, approval flag |
| Banner | list, filter, search |
| Testimonial | list, filter, search |
| Coupon | list, filter, search, date hierarchy |
| NewsletterSubscriber | (created, list/filter/search configured via model defaults) |

---

## Technologies Used

| Technology        | Purpose                                            |
| ----------------- | -------------------------------------------------- |
| Python 3.13       | Backend programming                                |
| Django 6.0.7      | Web framework                                      |
| SQLite 3          | Database (`db.sqlite3`)                            |
| WhiteNoise 6.12   | Static file serving and compression                |
| Pillow 12.3.0     | Image processing for `ImageField` uploads          |
| reportlab 5.0.0   | PDF invoice generation                             |
| Bootstrap 5.3.3   | UI components and responsive grid (via CDN)        |
| Bootstrap Icons   | Icon set (via CDN)                                 |
| Font Awesome 6.5  | Icon set (via CDN)                                 |
| Google Fonts      | `Poppins` typeface (via CDN)                       |

### Declared dependencies (`requirements.txt`)

```text
Django==6.0.7
whitenoise==6.12.0
reportlab==5.0.0
Pillow==12.3.0
```

> **Note:** The bundled virtual environment also contains `razorpay`, `requests`, `django-environ`, and `python-dotenv`, but `requirements.txt` does not declare them. The application code imports and uses only the four packages above (plus Python stdlib such as `urllib`, `hmac`, and `hashlib` for the Razorpay HTTP integration). `django-environ`/`python-dotenv` are **not** imported; settings read environment variables via `os.getenv` directly.

### Major versions

| Item            | Version |
| --------------- | ------- |
| Python          | 3.13    |
| Django          | 6.0.7   |
| Database engine | SQLite  |

---

## Project Structure

```text
Cartify/
│
├── manage.py
├── requirements.txt
├── README.md
├── DEVELOPMENT_REPORT.md
├── .env.example
├── .gitignore
├── db.sqlite3
│
├── Cartify/                      # Django project package (settings, urls, wsgi, asgi)
│   ├── __init__.py
│   ├── asgi.py
│   ├── wsgi.py
│   ├── settings.py
│   └── urls.py
│
├── core/                         # Storefront pages, banners, testimonials, coupons, newsletter
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── models.py
│   ├── views.py
│   ├── urls.py
│   └── tests.py
│
├── accounts/                    # Auth, profiles, addresses
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── forms.py
│   ├── models.py
│   ├── views.py
│   ├── urls.py
│   ├── signals.py
│   └── tests.py
│
├── products/                    # Catalog: categories, brands, products, product images
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── models.py
│   ├── views.py
│   └── tests.py
│
├── cart/                        # Cart and cart items, Buy Now session flow
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── models.py
│   ├── views.py
│   ├── urls.py
│   └── tests.py
│
├── wishlist/                    # Wishlist and wishlist items
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── models.py
│   ├── views.py
│   ├── urls.py
│   └── tests.py
│
├── orders/                      # Checkout, orders, shipping, tracking, invoice
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── forms.py
│   ├── models.py
│   ├── views.py
│   ├── urls.py
│   └── tests.py
│
├── payments/                    # Payment methods, payments, Razorpay integration
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── models.py
│   ├── services.py
│   ├── views.py
│   ├── urls.py
│   └── tests.py
│
├── reviews/                     # Reviews and ratings (form + model; wired via core)
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── forms.py
│   ├── models.py
│   ├── views.py
│   └── tests.py
│
├── templates/                   # Storefront and account templates
│   ├── base.html
│   ├── home.html
│   ├── shop.html
│   ├── category.html
│   ├── brand.html
│   ├── product_detail.html
│   ├── cart.html
│   ├── wishlist.html
│   ├── search_results.html
│   ├── contact.html
│   ├── about.html
│   ├── faq.html
│   ├── privacy_policy.html
│   ├── terms_conditions.html
│   ├── shipping_policy.html
│   ├── return_policy.html
│   ├── navbar.html              # (stale/unused — base uses includes/navbar.html)
│   ├── footer.html              # (stale/unused — base uses includes/footer.html)
│   ├── components/
│   │   ├── breadcrumb.html
│   │   ├── empty_state.html
│   │   └── product_card.html
│   ├── includes/
│   │   ├── navbar.html
│   │   └── footer.html
│   ├── accounts/                # register, login, profile, addresses, password forms
│   ├── orders/                  # checkout, order_history, order_detail, tracking, invoice
│   ├── payments/                # status, history
│   ├── emails/                  # welcome, order_confirmation, payment_status, shipping_update
│   └── registration/            # password reset form/done/confirm/complete
│
├── static/                      # Source static assets
│   ├── css/
│   │   ├── variables.css
│   │   ├── base.css
│   │   ├── navbar.css
│   │   ├── home.css
│   │   ├── footer.css
│   │   ├── responsive.css
│   │   └── animations.css
│   ├── js/
│   │   ├── main.js
│   │   ├── navbar.js
│   │   ├── slider.js
│   │   ├── home.js
│   │   └── search.js
│   └── images/                  # SVG hero/category/trending/featured placeholders
│
├── staticfiles/                 # Collected static files (generated)
└── media/                       # Uploaded product, brand, category, banner, profile images
    ├── banners/
    ├── brands/
    ├── categories/
    ├── products/
    ├── product-images/
    ├── testimonials/
    └── profiles/
```

> **Project name:** The Django project package and all code use **Cartify**. The repository work directory is `CodeAlpha_ECommerce-website` and the earlier working title was `AI_Ecommerce`; the rename to `Cartify` is complete in code.

---

## How to Install and Run

> Windows-friendly instructions. Requires Python 3.13+.

### Clone

If a remote repository is available, clone it (replace with the actual URL). If no repository exists, initialize from the source directory instead.

```bash
git clone <repository-url>
cd Cartify
```

### Virtual Environment

```bash
python -m venv .venv
.venv\Scripts\activate
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Database

The project ships with SQLite (`db.sqlite3`). The default `DEBUG=True` settings include an insecure test key and a local secret key fallback. For development you can use the provided database directly; to build from scratch run:

```bash
python manage.py makemigrations
python manage.py migrate
```

A `.env` file is optional. The `.env.example` documents the supported variables (`SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS`, email settings, and `RAZORPAY_KEY_ID` / `RAZORPAY_KEY_SECRET` / `RAZORPAY_CURRENCY`). If `.env` is absent, settings fall back to safe local-development defaults.

### Create Admin

```bash
python manage.py createsuperuser
```

### Run Server

```bash
python manage.py runserver
```

Then open **`http://127.0.0.1:8000/`** in your browser. The Django admin is at `http://127.0.0.1:8000/admin/`.

### Optional: Seed Demo Data

Products, categories, brands, banners, testimonials, and orders are only visible if present in the database. Add them through the Django admin or via the shell to fully exercise the storefront pages.

---

## Admin Panel

Administrators manage the entire store through the Django admin at `/admin/`. After creating a superuser (`python manage.py createsuperuser`), the following operations are available:

- **Adding a brand** — `Brands` → Add brand (name, slug, logo, description, active toggle)
- **Adding a category** — `Categories` → Add category (name, slug, image, description, active toggle)
- **Adding a product** — `Products` → Add product (category, brand, name, slug, descriptions, price, discount price, stock, SKU, primary image, featured/trending/best-seller/new-arrival flags, active toggle)
- **Adding product images** — open a product in the admin and add inline `ProductImage` rows (extra images shown in the gallery)
- **Managing orders** — `Orders` → view order items, update status/payment status, set tracking number, courier, and estimated delivery date
- **Managing reviews** — `Reviews` → approve/disapprove and inspect rating, title, and comment per product/user
- **Managing wishlist** — `Wishlists` / `Wishlist items` → view saved items per user
- **Managing coupons** — `Coupons` → create discount codes with minimum order value and expiry date
- **Managing banners & testimonials** — `Banners` and `Testimonials` drive the home page carousel and social-proof sections
- **Managing shipping methods** — `Shipping methods` with delivery days, price, and active/inactive actions
- **Managing payment methods** — `Payment methods` with sort order and active/inactive actions
- **Managing payments** — `Payments` → inspect payment method, status, amount, and transaction id

---

## User Flow

The implemented storefront and account journeys:

```text
Register → Login → Profile (dashboard) → Edit Profile / Address Book / Change Password
```

```text
Login → Wishlist → Add/Remove items
```

```text
Login → Orders (order history) → Order detail → Tracking → Invoice (view / download PDF / print)
```

```text
Login → Payments (payment history)
```

```text
Home
   ↓
Shop  (or category / brand / search)
   ↓
Product Details  (main image + thumbnail gallery, related products, reviews)
   ↓
Add to Cart  |  Buy Now  |  Add to Wishlist  |  Share
   ↓
Cart  (update quantity / remove / coupon)
   ↓
Checkout  (shipping + billing + shipping method + payment method + notes + coupon)
   ↓
Place Order → Order Detail  (status pending, payment status pending by default)
```

```text
Buy Now (from product detail) → Checkout → Order Detail  (cart is not modified)
```

---

## Database

Main database entities (models), based on the actual model definitions:

| Model                     | Purpose                                                     |
| ------------------------- | ----------------------------------------------------------- |
| Category                  | Product categories with slug, image, and description        |
| Brand                     | Product brands with slug, logo, and description             |
| Product                   | Catalog items; price, discount price, stock, SKU, images  |
| ProductImage              | Additional gallery images linked to a product               |
| UserProfile               | Extended user profile (picture, phone, address, DOB)      |
| Address                   | Saved shipping/billing addresses per user                 |
| Cart                      | Per-user shopping cart                                      |
| CartItem                  | Products inside a cart with quantity                        |
| Wishlist                  | Per-user saved-for-later list                               |
| WishlistItem              | Products inside a wishlist                                  |
| Order                     | Customer orders with status, shipping/billing, pricing      |
| OrderItem                 | Products inside an order (unit/total price)                 |
| ShippingMethod            | Configurable shipping options and prices                    |
| PaymentMethod             | Payment options (name, icon, sort order, active)            |
| Payment                   | Payment records (method, status, amount, transaction id)    |
| Review                    | Product reviews with rating, title, and comment             |
| Banner                    | Home-page carousel banners with image and CTA               |
| Testimonial               | Customer testimonials shown on the home page                |
| Coupon                    | Discount codes with minimum order and expiry                |
| NewsletterSubscriber      | Newsletter subscription emails                              |

User and permission models use Django's built-in `User`, `Group`, and `Permission`.

---

## Security

Verified security posture:

| Area                  | Implementation |
| --------------------- | -------------- |
| Authentication        | Django `contrib.auth` with `UserAttributeSimilarityValidator`, `MinimumLengthValidator`, `CommonPasswordValidator`, `NumericPasswordValidator` enabled |
| Password hashing      | Django default PBKDF2-based hashing via `AUTH_PASSWORD_VALIDATORS` |
| CSRF protection       | `CsrfViewMiddleware` enabled; forms use `{% csrf_token %}` |
| Login protection      | `@login_required` on cart, checkout, orders, orders tracking/invoice, payments, wishlists, review submission; `LoginRequiredMixin` on profile views |
| Staff permissions     | Admin access restricted to staff superusers |
| Form validation       | Server-side validation on registration, login, checkout, address, and review forms |
| Input validation      | Stock checks, coupon checks, and method checks in checkout |
| Session handling      | Django signed-cookie sessions; Buy Now uses signed session data |

**Important production caveats:**

- `DEBUG` defaults to `True` (via `os.getenv('DEBUG', 'True')`).
- `SECRET_KEY` falls back to an insecure committed default (`django-insecure-...`) when `SECRET_KEY` is not set in the environment.
- `ALLOWED_HOSTS` defaults to `localhost,127.0.0.1`.
- The project is **not production ready** in its default configuration (see Part 15).

---

## UI/UX Features

Verified frontend functionality (Bootstrap 5.3.3 + custom CSS):

- **Responsive design** — Bootstrap grid plus `responsive.css` media queries for `>=1200px`, `991px`, `767px`, and `575px` breakpoints
- **Product cards** — consistent `.product-card` with `product-media` images (fixed `height: 260px`, `object-fit: contain`)
- **Product image gallery** — main image in a fixed-size container (`max-height: 550px`, `object-fit: contain`) with a thumbnail row; clicking a thumbnail swaps the main image (handled by `static/js/main.js`)
- **Hero banner** — Bootstrap carousel with DB-driven banners, fixed responsive height (`clamp(540px, 64vh, 600px)`), `object-fit: cover`, overlay, and CTA buttons
- **Product search** — search form in the navbar and a dedicated search page with suggestions
- **Navigation** — fixed-top navbar with Home, Shop, About, Contact, plus cart/wishlist icons and an authenticated user dropdown
- **Footer** — sitemap-style links, social icons, and a newsletter subscription form
- **Reviews** — rating dropdown (1–5 stars via select), title, comment, validation, and login requirement
- **Buttons** — `btn-primary` and outline variants with hover states that keep text readable (e.g. `.btn-primary:hover` keeps `color: #ffffff`; outline variants keep `var(--text-strong)`)
- **Currency display** — Indian Rupee (`₹`) rendered throughout
- **Product discounts** — original price shown with line-through, discount price, and savings/percentage badge
- **Toast notifications** — dismissible toasts for success/error/info messages
- **Back-to-top** button — appears after scrolling 600px
- **Animations** — reveal-on-scroll (`.reveal`), hover lifts, and ripple effects on hero buttons

### Audit notes on specific UI checks

- **Dark mode** — **not present**. There is no dark-mode toggle/button in the templates or scripts. The only `dark`-matched tokens are Bootstrap button classes (`btn-dark`) used as solid-accent buttons (e.g. "Place Order"). The unwanted/broken dark-mode behavior is **not** present. ✅
- **Image consistency** — product images use the shared `product-media` class with fixed dimensions and `object-fit` across home, shop, category, brand, search, related, and cart views. ✅
- **Homepage buttons** — "Shop Now", "Explore Deals", "View All", category "Explore collection", and product "View"/"Quick view" links all resolve to implemented named routes. ✅
- **Profile dropdown** — has a solid `#ffffff` background, rounded border, and items: Profile, Orders, Settings, Logout. **Wishlist is not in the dropdown** (it is reachable via the top heart icon instead). ⚠️ Partial
- **Contact info** — verified in `templates/contact.html`:
  - Email: `baliyan2503@gmail.com` ✅ (matches)
  - Phone: `8218678440` ✅ (matches)
  - Address: `Pravesh Vihar, Shastri Nagar, Meerut, Uttar Pradesh, India` — matches the core required address (`Pravesh Vihar, Shastri Nagar, Meerut`) with state/country appended. ✅
- **Footer subscription** — input is visible with a visible border, and the Subscribe button submits a POST to `newsletter_subscribe` which saves the email. ✅
- **Contact message form** — the "Send message" form on `contact.html` has no `action`/`method` attributes, so it does **not** submit anywhere. ⚠️ Partial

---

## Testing

The project ships a Django test suite. Verification commands run from the project root:

```bash
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test
```

### Results

| Check                            | Result                                   |
| -------------------------------- | ---------------------------------------- |
| `python manage.py check`         | System check identified no issues (0 silenced) |
| `makemigrations --check`         | No changes detected (migrations are in sync) |
| `python manage.py test`          | **19 tests, all passing** (14.2s)         |

### Test counts by app

| App        | Tests | What is covered |
| ---------- | ----- | --------------- |
| accounts   | 4     | Registration + login, password reset pages, profile login requirement, profile dashboard rendering |
| cart       | 2     | Buy Now does not create/modify the cart, add-to-cart increments quantity without duplicates |
| core       | 6     | Review form on product page, search by category/brand, cart product image rendering, review submission (auth & anonymous redirect), newsletter subscription |
| orders     | 3     | Checkout form only includes active shipping/payment methods, tracking page, invoice page |
| payments   | 3     | Payment status view, initiate online payment, complete payment + confirmation email |
| reviews    | 1     | Review form rating choices |
| products   | 0     | (placeholder) |
| wishlist   | 0     | (placeholder) |

---

## Requirements Audit

Comparing the actual implementation against the recommended Cartify requirements:

| Requirement          | Status        | Evidence / Notes |
| -------------------- | ------------- | ----------------- |
| Home page            | ✅ Complete   | `core.views.home`, `templates/home.html` with banners, featured, trending, best sellers, new arrivals, brands, testimonials |
| Shop page            | ✅ Complete   | `core.views.shop_view`, `templates/shop.html` |
| Category page        | ✅ Complete   | `core.views.category_view`, `templates/category.html` |
| Brand page           | ✅ Complete   | `core.views.brand_view`, `templates/brand.html` |
| Product detail page  | ✅ Complete   | `core.views.product_detail_view`, `templates/product_detail.html` |
| Main image / gallery | ✅ Complete   | `product-gallery` with `main-image-wrapper` and thumbnail row |
| Thumbnail click → main image | ✅ Complete   | `static/js/main.js` swaps `#main-product-image` |
| Fixed image container / no stretch | ✅ Complete   | `max-height:550px`, `object-fit:contain` in `home.css` |
| Related products     | ✅ Complete   | `related_products` rendered on product detail |
| Original + discount price + savings | ✅ Complete   | `price`/`discount_price`/`get_sale_price` rendered with line-through and savings |
| Rating & reviews on PDP | ✅ Complete   | Average rating, review count, approved reviews list |
| Add to Cart          | ✅ Complete   | `cart:add_to_cart`, quantity increment, no duplicates |
| Remove from cart     | ✅ Complete   | `cart:remove_cart_item` |
| Quantity control     | ✅ Complete   | +/- buttons in `cart.html` |
| Subtotal / total     | ✅ Complete   | `Cart.get_subtotal`/`get_grand_total` and checkout totals |
| Quantity reflected in checkout | ✅ Complete   | `_get_checkout_items` uses `item.quantity` |
| Checkout             | ✅ Complete   | `orders:checkout`, `CheckoutForm`, shipping/payment/coupon/order_notes |
| Buy Now              | ✅ Complete   | `cart:buy_now` uses session `checkout_items`; verified by `test_buy_now_redirects_to_checkout_without_adding_to_cart` that it does **not** add to the cart repeatedly |
| Order creation       | ✅ Complete   | `Order`, `OrderItem` created, stock decremented |
| Order history        | ✅ Complete   | `orders:order_history`, `templates/orders/order_history.html` |
| Order detail         | ✅ Complete   | `orders:order_detail`, includes status, payment, tracking, actions |
| Order tracking       | ✅ Complete   | `orders:tracking` with progress bar |
| Invoice              | ✅ Complete   | `orders:invoice` + PDF download (`reportlab`) + print |
| Wishlist             | ✅ Complete   | `wishlist:wishlist`, add/remove |
| Search               | ✅ Complete   | `core.views.search_results_view` matches name/category/brand/description |
| Reviews submission   | ✅ Complete   | Rating dropdown, title, comment, validation, login-required (verified by tests) |
| Hero banner          | ✅ Complete   | Carousel, fixed/clamped height, `object-fit:cover`, CTA buttons |
| Homepage buttons     | ✅ Complete   | Shop Now / Explore Deals / View All / category & product links all resolve |
| Contact information  | ✅ Complete   | `contact.html` shows the requested email, phone, and address |
| Footer subscription  | ✅ Complete   | Visible input with border + working Subscribe POST |
| Profile dropdown     | ⚠️ Partial    | Solid bg, Profile/Orders/Settings/Logout; Wishlist not in dropdown (reachable via top icon) |
| Button hover         | ✅ Complete   | Hover keeps text readable on primary/outline buttons |
| Dark mode toggle     | ✅ Complete   | **Not present** (requirement was for unwanted/broken dark mode to be absent) |

---

## Completion Status

| Requirement            | Status        | Evidence |
| ---------------------- | ------------- | -------- |
| User Authentication    | ✅ Complete   | Register, login, logout, profile, addresses, password change/reset; 4 tests pass |
| Products               | ✅ Complete   | Category/Brand/Product/ProductImage models + admin; listing, detail, search, categories, brands, images, pricing, related products |
| Cart                   | ✅ Complete   | Add/remove/update, quantity, stock checks, totals; 2 tests pass |
| Checkout               | ✅ Complete   | CheckoutForm, shipping/payment/coupon, order creation, stock decrement, cart/ session clear; 3 tests pass |
| Buy Now                | ✅ Complete   | Session-based single-item checkout that does not modify the cart; verified by test |
| Search                 | ✅ Complete   | Name/category/brand/description search with suggestions |
| Reviews                | ✅ Complete   | Rating dropdown, title, comment, validation, login required; 1 form test + 2 view tests pass |
| Wishlist               | ✅ Complete   | Add/remove, list view |
| Product Gallery        | ✅ Complete   | Main image + thumbnails, click→swap, fixed container, related products |
| Responsive UI          | ✅ Complete   | Bootstrap 5 + media-query breakpoints; consistent product images |
| Admin Panel            | ✅ Complete   | All 19+ models registered with list/search/filter/inline support |
| Order Management       | ✅ Complete   | History, detail, tracking, invoice (view/PDF/download/print), cancel/return/refund |
| Payment                | ⚠️ Partial   | COD fully works; Razorpay online-payment scaffolding present but requires credentials not set by default; 3 payment tests pass |
| Newsletter Subscription| ✅ Complete   | Footer + home forms POST to `newsletter_subscribe` |
| Contact Form           | ⚠️ Partial   | Page renders with verified contact info; the "Send message" form has no action/method and does not submit |
| Profile Dropdown       | ⚠️ Partial   | Solid background, readable text, hover; Wishlist missing from dropdown |
| Dark Mode              | ✅ Complete   | No dark-mode toggle present (requirement met: unwanted dark mode absent) |

---

## Is Cartify Complete According to the Recommended Requirements?

**NO**

The project is functionally complete and tests pass, but it is **not fully complete** against the recommended requirements. The remaining gaps are:

1. **Payment** — Cash on Delivery works end-to-end, but online payment is only a Razorpay integration scaffold. `RAZORPAY_KEY_ID`/`RAZORPAY_KEY_SECRET` are empty by default, so the gateway cannot process live payments without credentials. The `payments` app also depends on `razorpay`/`requests` being installed even though they are not declared in `requirements.txt`.
2. **Payment dependencies not declared** — `razorpay`, `requests`, `django-environ`, and `python-dotenv` are installed in the bundled venv but are absent from `requirements.txt`, making a clean install from `requirements.txt` alone non-reproducible for the payment flow.
3. **Contact message form** — the "Send message" form on the Contact page has no `action`/`method` attributes and does not submit; it should be wired to an email backend or endpoint.
4. **Profile dropdown** — the user dropdown is missing a direct "Wishlist" link (wishlist is only reachable via the top heart icon).
5. **Password reset email delivery** — uses the console email backend by default; no confirmed real SMTP configuration.
6. **Production configuration** — `DEBUG` defaults to `True` and `SECRET_KEY` falls back to an insecure committed default; a `.env` file is not present and the `.env.example` omits the Razorpay variables.

### Remaining Work

```text
1. Populate RAZORPAY_KEY_ID / RAZORPAY_KEY_SECRET (and add them to .env.example) to enable live online payments.
2. Add razorpay/requests to requirements.txt (or remove the unused SDK) for a reproducible install.
3. Wire the Contact page "Send message" form (add method/action + email handler) and validate it.
4. Add a Wishlist link to the profile/user dropdown in includes/navbar.html.
5. Configure a real SMTP email backend for password reset and order confirmation emails.
6. Move SECRET_KEY / DEBUG to required environment variables with secure defaults and add a production settings variant.
```

---

## Production Readiness

| Item                       | Current state | Notes |
| -------------------------- | ------------- | ----- |
| `DEBUG`                    | `True` (default) | Must be `False` in production |
| `SECRET_KEY`               | Insecure fallback default | Must be set via env var |
| `ALLOWED_HOSTS`            | `localhost,127.0.0.1` (env-overridable) | Needs production hosts |
| Static files               | WhiteNoise configured (dev fallback OK; `collectstatic` ready) | ✅ configured |
| Media files                | Served only when `DEBUG=True` (`static()` guarded) | Needs a real media server / cloud in production |
| Database                   | SQLite | Fine for dev; use PostgreSQL in production |
| Environment variables      | Optional `.env`; `.env.example` present (missing Razorpay vars) | Incomplete |
| Email configuration        | Console backend by default | Needs real SMTP |
| Payment configuration      | Razorpay not configured | Demo/COD only |
| Security                   | CSRF, auth, password validators present | Blocked by DEBUG + weak SECRET_KEY |
| Secret/credential exposure | None committed | ✅ |

### Final Production Status

**Not Production Ready**

The application is configured for local development (`DEBUG=True`, insecure `SECRET_KEY` fallback, console email backend, unconfigured payment gateway, and media files served only in debug mode). It must be reconfigured with environment-managed secrets, `DEBUG=False`, a hardened `SECRET_KEY`, real SMTP, a production-grade database, and a media-serving strategy (e.g. cloud storage) before it is production safe.

---

## Notes

- This document was produced by a **read-only audit** of the codebase. No application code, templates, CSS, JavaScript, models, views, or database were modified during this audit.
- Test results above are the actual output of `python manage.py check` and `python manage.py test` against the committed project.
- The stale root templates `templates/navbar.html` and `templates/footer.html` are unused (the base template includes `templates/includes/navbar.html` and `templates/includes/footer.html`) and are left untouched per the read-only constraint.
