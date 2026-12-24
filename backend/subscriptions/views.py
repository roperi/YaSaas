import logging
import stripe
from django.conf import settings
from django.contrib.auth.models import User, Group
from django.db import transaction
from django.http.response import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt

from .models import StripeCustomer


@csrf_exempt
def stripe_config(request):
    if request.method == 'GET':
        stripe_config = {'publicKey': settings.STRIPE_PUBLISHABLE_KEY}
        return JsonResponse(stripe_config, safe=False)


@csrf_exempt
def stripe_webhook(request):
    logger = logging.getLogger('subscriptions')

    stripe.api_key = settings.STRIPE_SECRET_KEY
    endpoint_secret = settings.STRIPE_ENDPOINT_SECRET
    payload = request.body
    sig_header = request.META['HTTP_STRIPE_SIGNATURE']
    event = None

    try:
        event = stripe.Webhook.construct_event(
            payload, sig_header, endpoint_secret
        )
    except ValueError as e:
        # Invalid payload
        return HttpResponse(status=400)
    except stripe.SignatureVerificationError as e:
        # Invalid signature
        return HttpResponse(status=400)

    event = event.to_dict()
    event_type = event['type']
    event_object = event['data']['object']

    if event_type == 'checkout.session.completed':
        logger.info(f'Processing an `{event_type}` Stripe event')
        grant_access(event_object, logger)
    elif event_type == 'customer.subscription.deleted':
        logger.info(f'Processing an `{event_type}` Stripe event')
        revoke_access(event_object, logger)
    else:
        logger.info(f"Event {event_type} is not one of the available choices so it won't be handled")

    return HttpResponse(status=200)


def get_product_name(subscription_id):
    """Return the name of the subscribed product, which is also the Group name."""
    subscription = stripe.Subscription.retrieve(subscription_id)
    product_id = subscription['items']['data'][0]['price']['product']
    return stripe.Product.retrieve(product_id).name


@transaction.atomic
def grant_access(session, logger):
    user = User.objects.get(id=session['client_reference_id'])
    # A returning subscriber may already have a record
    StripeCustomer.objects.update_or_create(
        user=user,
        defaults={
            'stripeCustomerId': session['customer'],
            'stripeSubscriptionId': session['subscription'],
        },
    )
    logger.info(f'{user.username} (user #{user.id}) just subscribed.')

    product_name = get_product_name(session['subscription'])

    logger.info(f'Adding {user.username} (user #{user.id}) to Group `{product_name}`')
    user.groups.add(Group.objects.get(name=product_name))

    logger.info(f'Granting {user.username} (user #{user.id}) with staff status')
    user.is_staff = True
    user.save()


@transaction.atomic
def revoke_access(subscription, logger):
    customer = StripeCustomer.objects.filter(stripeSubscriptionId=subscription['id']).first()
    if customer is None:
        logger.info(f"No user has subscription {subscription['id']}, nothing to revoke")
        return

    user = customer.user
    product_name = get_product_name(subscription['id'])

    logger.info(f'Removing {user.username} (user #{user.id}) from Group `{product_name}`')
    user.groups.remove(Group.objects.get(name=product_name))

    logger.info(f'Revoking {user.username} (user #{user.id}) staff status')
    user.is_staff = False
    user.save()
