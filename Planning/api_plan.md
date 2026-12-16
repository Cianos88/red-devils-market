# API plan

Red Devils Market returns JSON from its own API. Buyers and vendors must sign in to read the shop data. Vendors must sign in as vendors to create stores and products or read reviews. A vendor can add a product only to a store they own, and can retrieve reviews only for their own products.

## Endpoints

| Method | Path | Access | Purpose |
| --- | --- | --- | --- |
| GET | `/api/vendors/<vendor_id>/stores/` | Signed-in buyer or vendor | List a vendor's stores |
| GET | `/api/stores/<store_id>/products/` | Signed-in buyer or vendor | List active products that are in stock |
| POST | `/api/stores/` | Signed-in vendor | Create a store owned by the signed-in vendor |
| POST | `/api/stores/<store_id>/products/add/` | Owning vendor | Add a product to one of the vendor's stores |
| GET | `/api/vendor/reviews/` | Signed-in vendor | List reviews for the vendor's products |

Basic authentication and session authentication are supported. The API does not accept an owner or store from the request body as the authority for ownership: the signed-in vendor and URL are used instead. Invalid input returns HTTP 400, unauthenticated requests are denied, and a vendor attempting to use another vendor's store receives HTTP 404.

The external API example uses `GET /external-posts/` to display sample posts from JSONPlaceholder. An optional `userId` query parameter filters those posts, for example `/external-posts/?userId=1`.
