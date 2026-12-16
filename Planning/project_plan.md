# Django eCommerce Application - Part 2

## Project goal

Build Red Devils Market, a new Django application where buyers can shop across Manchester United supporter stores, vendors can manage their own stores and products, and buyers can check out and review products.

Part 2 extends the existing Django project and app with a REST API and an external API integration.

## Users and access

### Buyer

- Register and log in as a buyer.
- Browse products from different stores.
- Add products and quantities to a session-based cart.
- Check out and receive an emailed invoice.
- Leave a review for a product.
- A review is verified only if the buyer has purchased that product.

### Vendor

- Register and log in as a vendor.
- Create, view, edit and delete their own stores.
- Add, view, edit and delete products in their own stores.
- Manage only their own store and product records.

### Admin

- Use Django admin for administrative management.
- Create a superuser locally for development and review.

## Main data concepts

- **User:** Django authentication user, associated with a buyer or vendor role/group.
- **Store:** owned by a vendor; stores have a name and relevant descriptive details.
- **Product:** belongs to a store; has a name, description, price and stock quantity.
- **Order:** records a buyer's completed checkout and totals.
- **Order item:** records each purchased product, quantity and price at purchase time.
- **Review:** connects a buyer to a product, includes review text/rating, and records whether it is verified.

The exact fields and relationships will be finalised before migrations are created. Order items should preserve the price at checkout so later product price changes do not alter old invoices.

## Main use cases

1. Register a buyer or vendor and log in/out.
2. Browse stores and products as a buyer.
3. Add, update quantity, remove and view cart items.
4. Check out, create order records, reduce stock safely, clear the cart and send an invoice email.
5. Submit a review; mark it verified when a matching completed purchase exists.
6. Create and manage a vendor's own stores and products.
7. Request a password reset by email and use a time-limited reset link.

## Security and permissions

- Use Django authentication and hashed passwords; never store raw passwords.
- Validate registration input and use Django password validation.
- Require login for checkout, reviews and vendor management.
- Check role and ownership on every vendor store/product operation; hiding a button in a template is not enough.
- Use Django groups and permissions where they fit the buyer/vendor roles.
- Use CSRF protection on forms and accept state-changing actions only through POST requests.
- Store only product identifiers and quantities in the session cart; look up prices and availability from the database at checkout.
- Use expiring, single-use password reset tokens and do not expose whether an email address has an account.
- Keep email credentials out of source code. Use Django's console email backend during local development unless real email configuration is explicitly needed.

## Data and failure handling

- Use a relational database and create/apply Django migrations.
- Prevent checkout when a product is missing, inactive or out of stock; report the issue and keep the cart available for correction.
- Validate positive quantities and prices.
- Make checkout database changes together so an incomplete order does not leave stock or order records inconsistent.
- Handle invalid login, duplicate usernames, malformed forms, missing stores/products, expired or reused reset links, and email delivery failures with clear user feedback.
- Confirm the order is saved before attempting invoice delivery; log or report email failure without losing the completed order.

## Interface plan

- Public product/store browsing pages.
- Registration and login pages with clear buyer/vendor choice.
- Vendor dashboard with store and product management.
- Buyer cart page with item, quantity, unit price and subtotal.
- Checkout confirmation and order/invoice summary.
- Product detail page with reviews and verified-review labels.
- Password reset request and reset confirmation pages.
- Shared navigation that reflects the user's logged-in state and role.

## Testing plan

- Authentication: buyer/vendor registration, login, logout, invalid credentials and password validation.
- Permissions: anonymous access is redirected/denied; buyers cannot manage vendor inventory; vendors cannot edit another vendor's records.
- Stores/products: CRUD operations, validation and ownership filtering.
- Cart: add, change quantity, remove, persist across requests, and handle unavailable products.
- Checkout: correct totals, order and order-item creation, stock updates, cart clearing and invoice email content using Django's test email backend.
- Reviews: verified after purchase and unverified without purchase.
- Password reset: email generated, valid token accepted, expired/reused token rejected, password changed.
- Run the full Django test suite, then manually exercise the buyer and vendor flows in a browser.

## Build sequence

1. Use SQLite for the local relational database and keep the virtual environment outside the submission folder.
2. Create a new Django project and eCommerce app; add project documentation, dependency list and ignore rules.
3. Define models, relationships and admin registration; create and apply migrations.
4. Implement registration, login/logout, buyer/vendor roles and permissions.
5. Implement store and product browsing and vendor CRUD with ownership checks.
6. Implement the session cart and checkout/order records.
7. Add invoice email using a local development email backend.
8. Implement product reviews and verified status.
9. Add password reset email and expiring reset links.
10. Write and run tests for the use cases, then manually test the browser flows.
11. Prepare the final submission folder with the Planning documents, application source, diagrams, tests and setup instructions; exclude virtual environments and generated files.
12. Include the separate research answers on Python requests, JSON/XML and RESTful APIs in `research_answers.md`.

## Separate research task

The assignment also asks for research answers covering:

- What the Python `requests` module is and how it makes HTTP requests.
- JSON and XML uses, with at least four advantages and four disadvantages of each.
- What RESTful APIs are, how they work and what they are used for, with at least four advantages and four disadvantages.

The answers are provided separately from the application plan in `research_answers.md`.

## Part 2 additions

- Return store and in-stock product data as JSON to authenticated buyers and vendors.
- Let authenticated vendors create stores and add products to stores they own through the REST API.
- Let vendors retrieve reviews for their own products.
- Use serializers for the API representation and enforce roles and store ownership before saving data.
- Retrieve sample posts from JSONPlaceholder using a helper function in `shop/functions/jsonplaceholder.py`; accept an optional `userId` filter and show a useful fallback when the request fails.
- Test successful requests, role restrictions, ownership boundaries, post filtering and request failures.
