import hashlib
import hmac
import json
import time
from unittest.mock import patch

import stripe
from django.contrib.auth.models import Group, User
from django.test import TestCase, override_settings

SECRET = 'whsec_test'


@override_settings(STRIPE_SECRET_KEY='test', STRIPE_ENDPOINT_SECRET=SECRET)
class StripeWebhookTestCase(TestCase):
    """Stripe's API is faked, so these tests make no network calls."""

    def setUp(self):
        self.user = User.objects.create_user('bob', 'bob@example.com', 'password')
        self.group = Group.objects.create(name='Basic Plan')
        subscription = stripe.Subscription.construct_from(
            {'id': 'sub_1', 'items': {'data': [{'price': {'product': 'prod_1'}}]}}, 'test')
        product = stripe.Product.construct_from({'id': 'prod_1', 'name': 'Basic Plan'}, 'test')
        for target, value in (('stripe.Subscription.retrieve', subscription),
                              ('stripe.Product.retrieve', product)):
            patcher = patch(target, return_value=value)
            patcher.start()
            self.addCleanup(patcher.stop)

    def send(self, event_type, event_object, secret=SECRET):
        body = json.dumps({'id': 'evt_1', 'object': 'event', 'type': event_type,
                           'data': {'object': event_object}})
        timestamp = int(time.time())
        signature = hmac.new(secret.encode(), f'{timestamp}.{body}'.encode(), hashlib.sha256).hexdigest()
        response = self.client.post('/webhook/', body, content_type='application/json',
                                    HTTP_STRIPE_SIGNATURE=f't={timestamp},v1={signature}')
        self.user.refresh_from_db()
        return response.status_code

    def subscribe(self, subscription_id='sub_1', **kwargs):
        return self.send('checkout.session.completed', {
            'client_reference_id': str(self.user.id), 'customer': 'cus_1',
            'subscription': subscription_id}, **kwargs)

    def cancel(self, subscription_id='sub_1'):
        return self.send('customer.subscription.deleted', {'id': subscription_id, 'customer': 'cus_1'})

    def assertAccess(self, expected):
        self.assertEqual(self.user.is_staff, expected)
        self.assertEqual(self.group in self.user.groups.all(), expected)

    def test_subscribing_grants_access(self):
        self.assertEqual(self.subscribe(), 200)
        self.assertAccess(True)

    def test_cancelling_revokes_access(self):
        self.subscribe()
        self.assertEqual(self.cancel(), 200)
        self.assertAccess(False)

    def test_subscribing_again_restores_access(self):
        self.subscribe()
        self.cancel()
        self.assertEqual(self.subscribe('sub_2'), 200)
        self.assertAccess(True)

    def test_late_cancellation_of_an_old_subscription_is_ignored(self):
        self.subscribe()
        self.subscribe('sub_2')
        self.assertEqual(self.cancel('sub_1'), 200)
        self.assertAccess(True)

    def test_bad_signature_is_rejected(self):
        self.assertEqual(self.subscribe(secret='wrong'), 400)
        self.assertAccess(False)

    def test_unhandled_event_is_accepted(self):
        self.assertEqual(self.send('invoice.paid', {'id': 'in_1'}), 200)
