import json
import os
from unittest.mock import patch

from django.core import mail
from django.test import TestCase


class ContactFormTestCase(TestCase):
    @patch.dict(os.environ, {'SOURCE_EMAIL': 'from@example.com', 'DESTINATION_EMAIL': 'to@example.com'})
    def test_message_is_emailed(self):
        response = self.client.post(
            '/contact/', json.dumps({'name': 'Bob', 'email': 'bob@example.com', 'message': 'Hi'}),
            content_type='application/json')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(mail.outbox[0].to, ['to@example.com'])
        self.assertIn('Hi', mail.outbox[0].body)
