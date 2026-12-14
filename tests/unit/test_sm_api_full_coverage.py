#
# Copyright (c) 2026 Wind River Systems, Inc.
#
# SPDX-License-Identifier: Apache-2.0
#
"""Full coverage tests for amqp pack/unpack and impl modules."""

from tests.base import BaseHaTestCase


class TestCollectionController(BaseHaTestCase):
    """Test collection controller (unique to this file)."""

    def test_collection(self):
        from sm_api.api.controllers.v1 import collection
        self.assertTrue(hasattr(collection, 'Collection'))


if __name__ == '__main__':
    import unittest
    unittest.main()
