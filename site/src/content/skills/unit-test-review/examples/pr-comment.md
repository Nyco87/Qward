## Unit Test Review - run #2 ⛔

### Previous findings
| Id | Finding | Status |
|---|---|---|
| UTR-01 | 3 tests with a constant assertion | ✅ 2/3 fixed, `ignores expired coupons` left |
| UTR-02 | `GiftCard.redeem` error path not reached | ✅ fixed |
| UTR-03 | Free-delivery threshold changed from 30 € to 35 € | 🟦 bypassed by @quality-lead: "new threshold decided in BOOK-221" |
| UTR-04 | `applyCoupon` boundaries not tested | ❌ not fixed (bypass by the PR author ignored) |

### New findings
🟠 **UTR-05 · STATIC** · `refunds the gift card balance` (giftCard.test.ts:88) · the only check is `expect(refund).toBeDefined()`: any refund passes, including a wrong amount. The test name promises a balance.
🟠 **UTR-06 · INFERRED** · `Wishlist.moveToCart` (wishlist.ts:34) returns `false` when the book is out of stock, and the cart button uses that value; no test seems to check it.

<details><summary>1 🟡 / 🟢 finding</summary>

🟡 **UTR-07 · STATIC** · `test1` and `test2` (wishlist.test.ts:12, 19) · names that say nothing about the behaviour checked.
</details>

### Suggestions
- **Error guessing**: moving an out-of-stock book from the wishlist → `false`, the book stays in the wishlist and the cart is unchanged.
- **Boundary value analysis** on `applyCoupon`: cart of 49.99, 50 and 50.01 € with a coupon valid from 50 € → refused, accepted, accepted.
- **State transition**: gift card refunded twice → the second refund is refused, the balance does not change.

To bypass: `bypass-utr` then one line `- <id> / <reason>` per finding (not by the PR author)
