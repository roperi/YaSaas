# YaSaas

A Django and React starter project for selling access to your data by subscription.
Customers sign up, pay through Stripe, and browse the tables their plan includes.

[Get started](#get-started) · [Documentation](#documentation)

https://github.com/roperi/YaSaas/assets/9901508/6579f96b-c39b-438a-af55-c72245c2b4c1

## Why YaSaas

- **Your customers' dashboard is Django admin.** You define your data as Django
  models and customers get lists, search and detail pages, with no separate dashboard
  to build.
- **Plans are permission groups.** A customer who buys "Basic Plan" in Stripe joins the
  Django group called "Basic Plan" and sees only what that group may view. When the
  subscription ends, access is removed.
- **The public site is included.** A React landing page with services, products,
  pricing, about and contact sections, most of it editable from the admin.

It also includes account pages (signup, login, password reset), a login history, a log
of what users do in the admin, and light and dark modes.

![Landing page](../media/hero.png?raw=true)

![Pricing table](../media/pricing-table.png?raw=true)

## How it works

1. A visitor signs up and is sent to your Stripe pricing table.
2. They choose a plan and pay on Stripe's checkout page.
3. Stripe notifies YaSaas, which adds them to the group named after the plan and lets
   them into the admin.
4. They browse the data their group can view.
5. When Stripe reports that the subscription has ended, YaSaas removes the access.

## Not a good fit if

- **You want a custom customer dashboard.** The React part is only the public site;
  customers use Django admin.
- **You sell API access.** There is no customer API or API keys.
- **You need teams, or several subscriptions per customer.** Each user has one
  subscription at a time.
- **You do not want customers inside Django admin.** They get staff accounts limited by
  permissions, so you must set each group's permissions carefully.

## Get started

You need [Python](https://www.python.org/downloads/) 3.12 or 3.13 and
[Node.js](https://nodejs.org/). You do not need a Stripe account to see the site and
the admin.

**1. Get the code and install the backend.** In a terminal:

```bash
git clone https://github.com/roperi/YaSaas.git
cd YaSaas/backend
python3 -m venv venv
source venv/bin/activate      # on Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
```

**2. Create the database and your admin account.**

```bash
python manage.py migrate
python manage.py createsuperuser
```

**3. Install the frontend.**

```bash
cd ../frontend
npm install
cp .env.example .env
```

**4. Start both.** Keep the virtual environment active, as this also starts the backend:

```bash
npm start
```

Open http://localhost:3000 for the site. Its sections are empty until you add content at
http://localhost:8000/admin, where you sign in with the account from step 2.

Next, [connect Stripe](docs/stripe.md) and [add your own data](docs/data-products.md).

## Documentation

- [Stripe subscriptions](docs/stripe.md): plans, groups, webhooks and a test purchase
- [Your data](docs/data-products.md): models, permissions, and columns or actions per plan
- [Customizing](docs/customizing.md): content, colors, fonts, logo and analytics
- [Deployment](docs/deployment.md): production settings, Gunicorn and Nginx

## Status

A starting point to adapt, not a finished product. The backend uses Django 5.2, which
receives security fixes until April 2028. The frontend uses React 18 and Create React App, which
is [no longer developed](https://react.dev/blog/2025/02/14/sunsetting-create-react-app);
consider moving it to another build tool before a long-lived launch.

To run the backend tests, use `python manage.py test` in `backend/`. They do not
contact Stripe.

## License

[MIT](LICENSE).
Copyright © 2022 Bob's Programming Academy.
Copyright © 2023 Roperi.
