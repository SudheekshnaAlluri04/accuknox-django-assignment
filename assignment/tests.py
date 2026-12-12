from threading import current_thread

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.db import DEFAULT_DB_ALIAS, connections, transaction
from django.db.models.signals import post_save
from django.dispatch import Signal
from django.test import SimpleTestCase, TransactionTestCase

from .rectangle import Rectangle


class SignalExecutionTests(SimpleTestCase):
    def test_send_waits_for_the_receiver_to_return(self):
        signal = Signal()
        events = []

        def receiver(sender, **kwargs):
            events.append("receiver started")
            events.append("receiver finished")
            return "receiver result"

        signal.connect(receiver)
        events.append("before send")
        responses = signal.send(sender=SignalExecutionTests)
        events.append("after send")

        self.assertEqual(
            events,
            ["before send", "receiver started", "receiver finished", "after send"],
        )
        self.assertEqual(responses, [(receiver, "receiver result")])

    def test_receiver_runs_on_the_calling_thread(self):
        signal = Signal()
        caller_thread = current_thread()

        def receiver(sender, **kwargs):
            return current_thread()

        signal.connect(receiver)
        [(called_receiver, receiver_thread)] = signal.send(sender=SignalExecutionTests)

        self.assertIs(called_receiver, receiver)
        self.assertIs(receiver_thread, caller_thread)


class SignalTransactionTests(TransactionTestCase):
    def setUp(self):
        self.user_model = get_user_model()
        self.transaction_states = []
        self.group_name = "created-by-post-save"
        post_save.connect(self.create_group, sender=self.user_model, weak=False)
        self.addCleanup(post_save.disconnect, self.create_group, sender=self.user_model)

    def create_group(self, sender, instance, created, using, **kwargs):
        if created:
            self.transaction_states.append(connections[using].in_atomic_block)
            Group.objects.using(using).create(name=self.group_name)

    def test_caller_and_receiver_writes_roll_back_together(self):
        self.assertTrue(transaction.get_autocommit())

        with transaction.atomic():
            self.user_model.objects.create(username="rollback-demo")
            self.assertEqual(self.transaction_states, [True])
            self.assertTrue(Group.objects.filter(name=self.group_name).exists())
            transaction.set_rollback(True)

        self.assertFalse(self.user_model.objects.filter(username="rollback-demo").exists())
        self.assertFalse(Group.objects.filter(name=self.group_name).exists())

    def test_signal_does_not_start_a_shared_transaction_in_autocommit(self):
        self.assertTrue(transaction.get_autocommit(using=DEFAULT_DB_ALIAS))

        self.user_model.objects.create(username="autocommit-demo")

        self.assertEqual(self.transaction_states, [False])
        self.assertTrue(self.user_model.objects.filter(username="autocommit-demo").exists())
        self.assertTrue(Group.objects.filter(name=self.group_name).exists())


class RectangleTests(SimpleTestCase):
    def test_length_then_width_with_independent_iterators(self):
        rectangle = Rectangle(length=7, width=3)
        dimensions = iter(rectangle)

        self.assertEqual(next(dimensions), {"length": 7})
        self.assertEqual(next(dimensions), {"width": 3})
        with self.assertRaises(StopIteration):
            next(dimensions)

        self.assertEqual(list(rectangle), [{"length": 7}, {"width": 3}])
