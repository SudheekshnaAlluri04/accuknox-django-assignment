# Django Trainee assignment

This Django project answers the three signal questions and includes an iterable Python `Rectangle`. The examples are tests so each claim can be reproduced. The database tests use SQLite and Django's built-in `User` and `Group` models.

## Run the examples

Use Python 3.10 or newer.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py test assignment -v 2
```

The Django test runner creates and migrates the test database automatically.

## Django signals

1. **Synchronous dispatch.** With `Signal.send()` and a regular `def` receiver, the call waits for the receiver to finish. The first test checks that the receiver finishes before the caller resumes and that `send()` returns the receiver's result. Django 5.2 also supports `Signal.asend()` and adapts async receivers when needed. [Django signal dispatch](https://docs.djangoproject.com/en/5.2/topics/signals/#sending-signals)
2. **Caller thread.** The second test compares the caller's `current_thread()` object with the thread returned by the synchronous receiver. They are the same object.
3. **Caller transaction.** A synchronous receiver that writes through the same database connection participates in the caller's active transaction. In the rollback test, saving a user triggers `post_save`, whose receiver inserts a group. Both rows disappear when the caller rolls back. The autocommit test shows that sending a signal does not create a shared transaction when the caller has no active `atomic()` block. `TransactionTestCase` lets the examples exercise real transaction boundaries. [Django database transactions](https://docs.djangoproject.com/en/5.2/topics/db/transactions/)

## Iterable rectangle

`Rectangle` takes `length` and `width` and yields two dictionaries in order. Each call to `iter()` starts a fresh iterator.

```python
from assignment.rectangle import Rectangle

print(list(Rectangle(length=7, width=3)))
# [{'length': 7}, {'width': 3}]
```
