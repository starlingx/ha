#
# Copyright (c) 2026 Wind River Systems, Inc.
#
# SPDX-License-Identifier: Apache-2.0
#
"""Base test class for ha project tests."""
import os
import sys
import unittest

PROJECT_ROOT = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__)))

# Ensure sub-packages are importable
for _sub in (
    'service-mgmt-tools/sm-tools',
    'service-mgmt-client/sm-client',
    'service-mgmt-api/sm-api',
):
    _path = os.path.join(PROJECT_ROOT, _sub)
    if _path not in sys.path:
        sys.path.insert(0, _path)


class BaseHaTestCase(unittest.TestCase):
    """Base test class with common setup.

    Provides project path setup and shared
    imports for all ha test classes.
    """

    project_root = PROJECT_ROOT

    @classmethod
    def setUpClass(cls):
        """Set up class-level test fixtures."""
        super().setUpClass()

    def import_or_skip(self, module_path):
        """Import module or skip test if unavailable.

        :param module_path: dotted module path
        :returns: imported module
        """
        try:
            return __import__(
                module_path, fromlist=[''])
        except (ImportError, Exception):
            self.skipTest(
                f'{module_path} not importable')


class SmToolsDbMixin:
    """Mixin providing sm_tools DB setup."""

    def _setup_sm_db(self):
        """Create temp SM database.

        :returns: str path to database
        """
        from tests.test_helpers import make_sm_db
        return make_sm_db()
