# Your data

The `backend/dataproduct` app is an example with three tables. Replace its models, or
create your own app.

## Create an app

In `backend/`, with the virtual environment active:

```bash
python manage.py startapp your_app_name
```

Add `'your_app_name'` to `INSTALLED_APPS` in `backend/backend/settings.py`. Define your
models in `your_app_name/models.py` and register them in `your_app_name/admin.py`, then run:

```bash
python manage.py makemigrations
python manage.py migrate
```

You can remove `'dataproduct'` from `INSTALLED_APPS` once you no longer need the example.

## Choose what each plan sees

In Django admin, open **Groups** and give each plan's group **view** permission on its
tables. Do not give customers add, change or delete permission unless you mean to.
Group names must match your [Stripe products](stripe.md).

## Show different columns per plan

```python
from django.contrib import admin
from .models import YourModel


@admin.register(YourModel)
class YourModelAdmin(admin.ModelAdmin):
    list_display = ['name', 'description']

    def get_list_display(self, request):
        columns = list(super().get_list_display(request))
        if request.user.is_superuser or request.user.groups.filter(name='Premium Plan').exists():
            columns.append('value')
        return columns
```

This changes the list only. A user who can view the table can still open a record and see
every field; use
[`get_fields`](https://docs.djangoproject.com/en/5.2/ref/contrib/admin/#django.contrib.admin.ModelAdmin.get_fields)
in the same way to hide a field there too.

## Offer actions per plan

```python
@admin.register(YourModel)
class YourModelAdmin(admin.ModelAdmin):
    actions = ['export_rows']

    def get_actions(self, request):
        actions = super().get_actions(request)
        if not (request.user.is_superuser or request.user.groups.filter(name='Premium Plan').exists()):
            actions.pop('export_rows', None)
        return actions

    @admin.action(description='Export selected rows')
    def export_rows(self, request, queryset):
        ...  # your code
```
