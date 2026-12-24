# Stripe subscriptions

You need a Stripe account. Use its test mode, which has its own keys, until everything works.

## 1. Create plans and matching groups

1. In Stripe, [create a product with a recurring price](https://support.stripe.com/questions/how-to-create-products-and-prices)
   for each plan, for example "Basic Plan".
2. In Django admin, open **Groups** and create a group **with exactly the same name as the
   product**. Give it **view** permission on the tables that plan includes. If the names
   differ, the customer pays but gets no access.
3. In Stripe, create a [pricing table](https://docs.stripe.com/payments/checkout/pricing-table)
   with those products. In its payment settings choose **Don't show confirmation page** and
   redirect customers to `http://localhost:8000/admin/`.

## 2. Add your keys

In `backend/.env`, set `STRIPE_PUBLISHABLE_KEY` and `STRIPE_SECRET_KEY`.
In `frontend/.env`, set `REACT_APP_PUBLISHABLE_KEY` and `REACT_APP_PRICING_TABLE_ID`.

## 3. Receive Stripe events

Stripe tells YaSaas about payments and cancellations through a webhook. On your own
computer, install the [Stripe CLI](https://docs.stripe.com/stripe-cli), then run:

```bash
stripe login
stripe listen --forward-to localhost:8000/webhook/
```

Keep the final `/`: without it, every event fails. The command prints a signing secret
starting with `whsec_`. Put it in `backend/.env` as `STRIPE_ENDPOINT_SECRET`, then restart
the application.

## 4. Make a test purchase

1. In a private browser window, open http://localhost:3000 and sign up. The confirmation
   email is printed in the terminal, not sent.
2. Choose a plan and pay with card `4242 4242 4242 4242`, any future expiry date and any CVC.
3. You should arrive in the admin and see only the tables that plan's group can view.

## What is handled

The code is in `backend/subscriptions/views.py`:

| Event | Result |
| --- | --- |
| `checkout.session.completed` | Adds the user to the plan's group and gives staff status |
| `customer.subscription.deleted` | Removes the user from the group and removes staff status |

Other events are ignored. Plan changes and failed payments are not handled until Stripe
ends the subscription. Each user has one subscription at a time: buying a second one
replaces the first in YaSaas but does not cancel it in Stripe.

## Going live

Create the products, pricing table and webhook again in live mode, and use the live keys.
Point the webhook at `https://api.your-domain-name.com/webhook/` with the two events above,
and redirect customers to `https://api.your-domain-name.com/admin/`. Stripe requires HTTPS.
