# vim: tabstop=4 shiftwidth=4 softtabstop=4

# Copyright 2011 OpenStack Foundation.
# All Rights Reserved.
#
#    Licensed under the Apache License, Version 2.0 (the "License"); you may
#    not use this file except in compliance with the License. You may obtain
#    a copy of the License at
#
#         http://www.apache.org/licenses/LICENSE-2.0
#
#    Unless required by applicable law or agreed to in writing, software
#    distributed under the License is distributed on an "AS IS" BASIS, WITHOUT
#    WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied. See the
#    License for the specific language governing permissions and limitations
#    under the License.
#
# Copyright (c) 2013-2014, 2026 Wind River Systems, Inc.
#


"""Task-local storage of variables."""

import contextvars
import weakref


class _TaskLocal(object):
    """Attribute store scoped to the current task.

    This replaces the eventlet greenthread-local stores this module used to
    provide. A contextvars.ContextVar gives one value per eventlet greenthread,
    per OS thread and per asyncio task, so the scoping is preserved without
    depending on eventlet being the concurrency provider.

    With weak=True the values are held by weak reference, as the WeakLocal class
    here did, so that storing a request context cannot keep it alive. Reading an
    attribute whose value has since been collected yields None rather than
    raising, which is what the previous implementation did and what the readers
    in this tree expect.

    Writes replace the backing dict rather than mutating it. A task's context may
    start as a copy of its parent's, so mutating a shared dict in place would let
    one task's values appear in another's.
    """

    def __init__(self, name, weak=False):
        object.__setattr__(self, '_var',
                           contextvars.ContextVar(name, default=None))
        object.__setattr__(self, '_weak', weak)

    def _values(self):
        return self._var.get() or {}

    def __getattr__(self, attr):
        # Only reached when normal attribute lookup fails, so _var and _weak
        # never come through here.
        values = self._values()
        if attr not in values:
            raise AttributeError(attr)
        value = values[attr]
        if self._weak:
            # A dead reference reads as None, as it did before.
            return value()
        return value

    def __setattr__(self, attr, value):
        if self._weak:
            value = weakref.ref(value)
        values = dict(self._values())
        values[attr] = value
        self._var.set(values)

    def __delattr__(self, attr):
        values = dict(self._values())
        if attr not in values:
            raise AttributeError(attr)
        del values[attr]
        self._var.set(values)


store = _TaskLocal('sm_api_store', weak=True)

# Kept for parity with the module this was vendored from; unused in this tree.
weak_store = _TaskLocal('sm_api_weak_store', weak=True)

# Values here are held directly. lockutils keeps a list in this store and
# mutates it in place, which a weak store could not support.
strong_store = _TaskLocal('sm_api_strong_store')
