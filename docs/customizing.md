# Customizing

## Content

Edit the hero, services, products, pricing, about and footer content in Django admin.

For a service's **icon**, use the name of an outlined
[Material icon](https://mui.com/material-ui/material-icons/?theme=Outlined) in lowercase with
underscores: `MonetizationOnOutlined` becomes `monetization_on_outlined`.

## Site

| To change | Edit |
| --- | --- |
| Section titles and subtitles | `Services.tsx`, `Products.tsx`, `Pricing.tsx`, `About.tsx` or `Contact.tsx` in `frontend/src/components/` |
| Hero buttons | `frontend/src/components/HeroButtons.tsx` |
| Colors | `frontend/src/theme/palette.ts` |
| Fonts | `frontend/public/index.html`, then `frontend/src/theme/theme.ts` |
| Site name | `frontend/src/layout/Header.tsx` and `Sidebar.tsx`, and the titles in `frontend/src/App.tsx` and `frontend/public/index.html` |
| Logo and favicon | `frontend/public/images/logo.svg` and `frontend/public/favicon.ico` |
| Google Analytics | the measurement ID in `frontend/src/App.tsx` |

## Admin and accounts

In `backend/backend/settings.py`, change `INDEX_TITLE`, `SITE_TITLE` and `SITE_HEADER` for the
admin's titles. These packages have their own settings:

- [django-jazzmin](https://django-jazzmin.readthedocs.io/): admin appearance
- [django-allauth](https://docs.allauth.org/en/latest/account/configuration.html): signup, login and social accounts
- [django-auth-style](https://github.com/girder/django-auth-style): account page appearance
- [django-easy-audit](https://github.com/soynatan/django-easy-audit): log of user actions
- [dj-user-login-history](https://pypi.org/project/dj-user-login-history/): login history
